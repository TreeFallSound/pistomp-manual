---
title: Audio & MIDI Menu
eleventyNavigation:
  parent: on-the-pedal
  key: audio-midi
  title: Audio & MIDI Menu
  order: 2
---

# Audio & MIDI Menu

Everything that applies to the whole device rather than to one plugin lives here: input gain, output volume, the global EQ, and the clock source. These settings sit outside your pedalboards, so they persist when you load a different board.

Open it from the **Audio & MIDI** icon in the LCD toolbar.

<img src="{{ '/assets/images/lcd-audio-midi.png' | url }}" alt="Audio & MIDI dialog" class="figure-narrow">


## Input gain and output volume

In this menu, Tweak2 sets Input Gain and Tweak3 sets Output Volume. pi-Stomp remembers both when you turn it off.

### Input Gain

Input Gain is how much of your instrument's signal goes into your pedalboard. New pedals start at −9 dB, which leaves room for plugins that boost the signal. To set it:

1. Play as loud as you ever will.
2. If an input LED turns red and Input Gain is above −4.5 dB, turn Input Gain down.
3. If it turns red at −4.5 dB or lower, turn down your instrument.

v2 has no input LEDs. Listen for distortion instead.

| LED | Input level |
|-----|-------------|
| Off | Below −40 dBFS |
| Green | −40 dBFS or higher |
| Yellow | −6 dBFS or higher |
| Red | 0 dBFS: the input clipped |

Why −4.5 dB? The input can only take so much signal, and Input Gain comes after it. If your instrument is too loud for the input, less gain makes the clipped sound quieter, but it is still clipped. Below −4.5 dB, yellow and red come on at lower levels to show this.

The LEDs show the level before your plugins. A high-gain board can make sound while the LED is off.

### Output Volume

Output Volume is how loud pi-Stomp is going to your amp or front-of-house. On v3, Tweak3 usually controls it outside this menu too. On v2, use the volume knob on the pedal: it connects directly to the output jacks.

## Global EQ

The iQAudioCodec's DAC has a built-in 5 band graphic equalizer you can use to affect all sound leaving your pi-Stomp's analog outputs. It costs no CPU whether it's switched on or off.

| Band | Type | Centre / cut-off at 48 kHz |
|------|------|---------------------------|
| Low | Low shelf | 87 Hz |
| L-Mid | Band-pass | 143 Hz |
| Mid | Band-pass | 628 Hz |
| H-Mid | Band-pass | 2596 Hz |
| High | High shelf | 9560 Hz |

Gain runs from −10.5 dB to +12 dB in 1.5 dB steps. The EQ is level with every band at +9 dB. With every band at 0 dB, the output is 12 dB quieter. Note that the frequencies are not user-editable and move with the sample rate; the table above is for 48 kHz. At 88.2 and 96 kHz, the EQ is unavailable due to hardware limitations.

Sound cards without the iQAudioCodec have no DAC EQ. On those cards, and at the sample rates that the codec does not support, the Equalizer row stays on the screen with an **[N/A]** badge. The bands are greyed out, and the NAV encoder goes past them. All the other controls in the menu operate as usual.

For surgical work, or anything needing a specific Q, reach for a plugin — see the [EQ editorial]({{ '/plugins/eq/' | url }}). Use this EQ for the broad "this room is boomy" correction you make once you hear the space.

## Clock source

Sets what the device's tempo follows. See [MIDI Implementation]({{ '/using/midi-implementation/' | url }}) for the MIDI side.

| Source | Behaviour |
|--------|-----------|
| **Internal** | The pi-Stomp keeps its own tempo. Tap tempo sets it |
| **Ableton Link** | Tempo is shared with any Link-enabled software or device on the network |
| **MIDI Clock Slave** | The pi-Stomp follows incoming MIDI clock |

MOD-UI owns the authoritative transport state; the LCD mirrors it, so a change made in either place shows up in the other.
