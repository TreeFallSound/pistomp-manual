---
title: Ethernet Audio (alpha)
eleventyNavigation:
  parent: going-further
  key: ethernet-audio
  title: Ethernet Audio (alpha)
  order: 3
---

# Ethernet Audio (alpha)

Connect the pi-Stomp to a Mac with an Ethernet cable and it becomes an audio device with 4 inputs and 2 outputs at 48 kHz. Record the pedalboard and the dry signal in your DAW at the same time, and send a stereo mix back. Your pedalboard keeps running.

> **This is alpha software.** Expect to restart it sometimes. It runs on Apple Silicon Macs only.

## What you need

- An Apple Silicon Mac with macOS 13 or later
- A pi-Stomp with the latest updates
- An Ethernet cable, and a USB Ethernet adapter if your Mac has no Ethernet port

Connect the cable directly from the Mac to the pi-Stomp. Audio does not run over Wi-Fi: the timing varies too much, and you hear dropouts.

## Set up your Mac

You do this one time.

### 1. Install the packages

Download the two `.pkg` files from the [PiStomp Companion releases page](https://github.com/TreeFallSound/pistomp-companion/releases). Install them in Terminal, `jack2` first:

```sh
sudo installer -pkg ~/Downloads/jack2-*.pkg -target /
sudo installer -pkg ~/Downloads/PiStompCompanion-*.pkg -target /
```

The packages are not signed, so macOS refuses a double-click.

The pi-Stomp has its half already. The `.deb` files on the releases page are for testing.

### 2. Put Wi-Fi first

The pi-Stomp has no internet connection to share. If macOS prefers the cable, your Mac goes offline.

1. Open System Settings → Network
2. Click **…** → **Set Service Order**
3. Drag **Wi-Fi** above your Ethernet adapter

### 3. Give the adapter a fixed address

Without this step, audio takes about 20 seconds to come back each time you connect the cable. With it, the link is ready in about 3 seconds.

1. Connect the cable, then find the name of your adapter:

```sh
networksetup -listallnetworkservices
```

2. Set the address. Replace `USB 10/100/1000 LAN` with the name of your adapter:

```sh
networksetup -setmanual "USB 10/100/1000 LAN" 169.254.125.10 255.255.0.0
```

3. Check it. **Router** must show `(null)`:

```sh
networksetup -getinfo "USB 10/100/1000 LAN"
```

If macOS refuses the change, put `sudo` in front of the command.

> **Do not set a router.** macOS looks for the router before it uses the cable. The pi-Stomp is not a router and does not answer, so macOS waits 60 seconds.

| Configure IPv4 | Link ready after you connect the cable |
|----------------|------------------------|
| Manual, no router | 3 s |
| Using DHCP (the macOS default) | 18 s |
| Manual, with a router | 61 s |

We measured these on one Mac with macOS 27. To go back to the default, use `networksetup -setdhcp` and the name of your adapter.

### 4. Open PiStomp Companion

The Companion has no window. Look for the pi-Stomp icon in the menu bar.

The first time, it opens Terminal and asks for the pi-Stomp password. This installs an SSH key, which lets the Companion start audio on the pi-Stomp for you. If you changed the hostname from `pistomp.local`, enter the new one in **Settings…**.

## Record

1. Connect the cable
2. Open PiStomp Companion and choose **Start JackBridge** from its menu
3. Wait for the menu to show **Linked to pi-Stomp** or **Ready**. This takes about 10 seconds
4. In your DAW, select **pi-Stomp** as the audio device

| Channel | Name | Signal |
|---------|------|--------|
| Inputs 1–2 | **ModOut1, ModOut2** | The pedalboard output |
| Inputs 3–4 | **In1, In2** | Your guitar, before the pedalboard |
| Outputs 1–2 | **Out1, Out2** | From the DAW to the pi-Stomp outputs |

In1, In2, Out1, and Out2 match the labels on the pi-Stomp. Record all four inputs. If you want a different tone later, you have the dry take to re-amp in the DAW. ModOut arrives after In by the delay of your pedalboard, so line the tracks up by ear before you blend them.

The device appears in System Settings → Sound too, so you can play any Mac audio through the pi-Stomp.

When you quit the Companion, audio stops on both ends.

## Change the routing

The Mac runs a JACK server, so you can connect other JACK programs to the pi-Stomp. The **Routing** menu in the Companion shows each pair of channels, and marks it **changed** when you have rewired it.

**Reset Audio Connections** puts the default connections back. The DAW keeps the device. The defaults also come back each time the pi-Stomp connects.

## On the pi-Stomp

Click the network icon in the toolbar and choose **Wired Connection**. The row only appears when the cable is connected.

<img src="{{ '/assets/images/lcd-ethernet-audio.png' | url }}" alt="The Ethernet Audio Interface screen" class="figure-narrow">

| Row | What it tells you |
|-----|-------------------|
| **IP** | The address of the wired port |
| **Sample Rate**, **Period** | The audio settings of the pi-Stomp |
| **xruns 1/5/15m** | Dropouts in the last 1, 5, and 15 minutes |
| **Link ports** | How many of the 6 channels are connected. **6/6 wired** is normal |

You only see **IP** until the Mac starts audio. The Mac starts and stops both ends, so there is nothing to turn on here.

**Mute MOD** silences the pedalboard at the pi-Stomp outputs. Use it when you monitor through the DAW, or you hear everything twice.

Watch the first xruns number during a take. If it climbs, see [Clicks and dropouts](#clicks-and-dropouts).

A row with ⚠ needs your attention:

| Warning | What to do |
|---------|------------|
| **Link: resyncing** | The pi-Stomp keeps losing the Mac. Choose **Restart JackBridge** in the Companion menu |
| **Adapters: 2 (duplicate)** | Two copies of the link are running. Choose **Restart JackBridge** |
| **Route: none**, or a name that starts with **wl** | Audio is not using the cable. Check the cable, then choose **Restart JackBridge** |

## Troubleshooting

Start with the menu bar. The first line of the Companion menu tells you what it is waiting for.

### Your Mac lost its internet connection

Wi-Fi is below Ethernet. See [Put Wi-Fi first](#2-put-wi-fi-first).

### Audio is slow to come back after you connect the cable

Check the address with `networksetup -getinfo`. If **Router** shows an address, repeat [step 3](#3-give-the-adapter-a-fixed-address).

### "A different program uses JACK"

MOD Desktop, Jamulus, and SonoBus can start their own JACK server. Quit them. The Companion starts by itself.

### The pi-Stomp never connects

1. Check that the menu does not show **Waiting for wired connection**. If it does, check the cable
2. Choose **Restart JackBridge** from the menu
3. Restart the route service:

```sh
sudo launchctl kickstart -k system/com.treefallsound.companion.route
```

### The DAW is silent

The DAW shows the pi-Stomp device even when JackBridge is stopped. Choose **Start JackBridge** in the Companion menu. If it runs already:

1. Open the **Routing** menu. If a pair is marked **changed**, choose **Reset Audio Connections**
2. Select the pi-Stomp device again in the DAW

A restart of JackBridge removes the device for a moment, and some DAWs do not pick it up again.

### Clicks and dropouts

Open **Settings…** → **Pi tuning** and raise **Net latency** and **Net ring** together. Then click **Apply**. Higher values add monitoring latency, so stop at the lowest pair that is clean.

### Reporting a problem

Choose **Network Diagnostics…** while the problem is happening. A restart clears the evidence. The Companion saves a report in `~/Library/Logs/JackBridge/`. Attach it to an [issue](https://github.com/TreeFallSound/pistomp-companion/issues) and say what you heard, and when.

## How it works

The pi-Stomp and the Mac each have their own audio clock, and no two clocks run at the same speed. The pi-Stomp resamples its audio to follow the Mac. You will not hear this on a guitar track, but a null test against the original will fail.

The transport is netJACK2, part of [JACK](https://jackaudio.org). The Mac side started as [JackRouter](https://github.com/madhatter68/JackRouter) by madhatter68. The source is at [pistomp-companion](https://github.com/TreeFallSound/pistomp-companion) and [jack2](https://github.com/TreeFallSound/jack2).
