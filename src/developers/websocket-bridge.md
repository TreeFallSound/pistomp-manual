---
title: WebSocket Bridge
eleventyNavigation:
  parent: developers
  key: websocket-bridge
  title: WebSocket Bridge
  order: 6
---

# WebSocket Bridge

The WebSocket bridge connects pi-Stomp to MOD-UI for real-time state synchronization — live parameter, bypass, and snapshot state via bidirectional messaging. It supplements the older `last.json` file monitor, which is still polled once a second to detect pedalboard changes (`modhandler.py` `poll_modui_changes()`).

## Architecture

`AsyncWebSocketBridge` (`modalapi/websocket_bridge.py`) runs a background daemon thread that owns the WebSocket connection to `ws://localhost:80/websocket`. It reconnects with exponential backoff, but only up to `MAX_RECONNECT_ATTEMPTS` (4); after that it calls `os._exit(1)` and lets systemd (`Restart=always`) restart the whole service rather than trying to self-heal indefinitely. The outbound command queue is flushed on every reconnect, so stale messages are dropped rather than replayed.

## Why keep the `last.json` poll?

`last.json` records the pedalboard **bundle path** (`save_last_bank_and_pedalboard`), which pi-stomp needs to load that board's `config.yml` and match plugins. The `loading_end` message carries only the display **title** and snapshot id — not the bundle, and potentially ambiguous. Dropping the poll would require MOD-UI to broadcast the bundle path over the socket first.

### Queues

- **Outbound**: `command_queue` (unbounded — never drops blend-mode messages under normal streaming; it is flushed on reconnect and on `loading_start`). `send_parameter(instance_id, symbol, value)` and `send_bpm(bpm)` enqueue typed commands. Backpressure monitoring: if the TCP write buffer exceeds 8 KB, outbound sends return `False` until it drains.
- **Inbound**: `received_queue`, drained by `get_received_messages()` on every 10ms tick. `output_set` messages (audio meters) are dropped at reception.

## Message protocol

`ws_protocol.py` (`modalapi/ws_protocol.py`) parses raw text into typed dataclasses.

### Inbound messages

`parse_message()` recognises every pattern below; anything else becomes `UnknownMessage`, which carries the raw string so unhandled traffic is visible rather than silently dropped.

| Pattern | Typed message | Effect |
|---------|---------------|--------|
| `param_set /graph/{inst} :bypass {v}` | `PluginBypassMessage` | Set bypass, redraw. Must match before the general `param_set` arm |
| `param_set /graph/{inst} {sym} {v}` | `ParamSetMessage` | Cache value, mirror to bound control |
| `patch_set {inst} {writable} {uri} {type} {value}` | `PatchSetMessage` | A plugin's writable property changed; replayed in full on reconnect |
| `midi_map /graph/{inst} {sym} {ch} {ctrl} {min} {max}` | `MidiMapMessage` | A MIDI binding was learned or assigned in MOD-UI |
| `add /graph/{inst} {uri} {x} {y} {bypassed} {ver} {env}` | `AddPluginMessage` | Connect/reconnect dump |
| `remove /graph/{inst}` | `RemovePluginMessage` | Plugin removed from the graph |
| `connect {from} {to}` | `ConnectMessage` | Port connected |
| `disconnect {from} {to}` | `DisconnectMessage` | Port disconnected |
| `add_hw_port /graph/{name} {type} {isOutput} {title} {index}` | `AddHwPortMessage` | Hardware port appeared |
| `remove_hw_port /graph/{name}` | `RemoveHwPortMessage` | Hardware port went away |
| `loading_start {isDefault}` | `LoadingStartMessage` | Pedalboard load began; opens the outbound-suppression window |
| `loading_end {snapshotId}` | `LoadingEndMessage` | Stash snapshot index; closes the outbound-suppression window |
| `pedal_snapshot {id} {name}` | `PedalSnapshotMessage` | In-board snapshot change |
| `transport {rolling} {beatsPerBar} {bpm} {syncMode}` | `TransportMessage` | Tempo and sync-mode state |
| `recording start {filename}` / `recording stop {filename} {duration}` | `RecordingStateMessage` | Session recording state; updates `Modhandler.recording` and footswitch LED overlays |
| `recording error {reason}` | `RecordingErrorMessage` | A recording command from this client was refused; logged, state unchanged |
| `truebypass {left} {right}` | `TrueBypassMessage` | Hardware true-bypass relay state |
| `size {width} {height}` | `SizeMessage` | MOD-UI canvas size |

Most arms have shorter fallback forms for truncated messages — `pedal_snapshot` alone parses to snapshot 0 with an empty name, for instance — so a missing trailing field degrades to a default rather than raising.

### Outbound messages

- `send_parameter(instance_id, symbol, value)` — set a plugin parameter
- `send_bpm(bpm)` — set tap tempo BPM

### Recording state

MOD-UI owns session recording. pi-Stomp sends `recording-start` or `recording-stop` over the WebSocket bridge; no worker thread or REST request is involved. `Modhandler.recording` follows only the `recording` WebSocket echo. A command refused by MOD-UI arrives as `recording error <reason>`, is logged, and leaves the state unchanged.

`Hardware._owns_recording()` attaches a `RecordingOverlay` to a footswitch when its resolved `longpress` contains `toggle_recording`. The overlay blinks once per second at 50% duty. The on phase returns `LedFrame(True, REC_COLOR)`; the off phase returns the base frame, so the normal LED state shows through. `Footswitch.refresh_led()` and `FootswitchWidget._draw()` both render that frame.

`set_current_pedalboard()` compares recording-overlay ownership before and after `Hardware.reinit()`. If recording is active, the previous pedalboard had a recording footswitch, and the new one has none, it sends `recording-stop`. A short press on the footswitch still runs the normal press binding.

## Optimistic updates

MOD-UI is authoritative for bypass and parameter state, but pi-Stomp updates its own indicators optimistically so the UI stays responsive. The inbound echo carries the absolute current value and reconciles if it ever differs.

**Footswitch press flow:**

1. `footswitch._on_switch()` emits a `SwitchEvent`; `handler._handle_footswitch()` flips local `toggled`, updates the LED immediately, and sends the absolute MIDI CC
2. mod-host applies bypass and echoes `param_set …/:bypass` to all clients
3. The echo parses to `PluginBypassMessage`; `modhandler` calls `plugin.set_bypass()`, and the LCD redraws through `_refresh_plugin()`, which runs from a subscription callback on the plugin's bypass field rather than being called directly (`pistomp/lcd320x240.py`)

Because the echo is absolute (not a delta), a wrong optimistic prediction is overwritten rather than compounded.

**Non-footswitch UI bypass** (e.g. tapping a plugin on the LCD):

1. WS `send_parameter` → mod-ui calls `host.bypass()`
2. `msg_callback_broadcast` skips the origin socket (us)
3. No echo arrives, so nothing would ever correct a local write MOD-UI did not
   receive. The path therefore *commits* (`Parameter.commit`): paint immediately,
   publish, and revert if the send never left — during a load, or under backpressure

## Outbound suppression during a load

`loading_start` .. `loading_end` brackets MOD-UI replaying a whole graph at pi-Stomp —
a board load, and the connect dump on every WebSocket connect. While the window is
open, inbound graph messages are replay rather than news, and outbound parameter sends
are refused. `set_current_pedalboard` also closes it, as the point pi-Stomp has caught
up with the board MOD-UI loaded; that covers the one case MOD-UI abandons its own
window, an aborted load returning before `loading_end`.

Nothing else may open it. A window nothing closes silently refuses every parameter
send for the rest of the session, and because a refused send reverts the value, the
LCD shows parameter dialogs that open but will not move.

## Ping/pong

`ping` messages receive a `pong` reply. `data_ready` messages are echoed back.
