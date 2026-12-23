---
title: Neural Amp Modeler (NAM)
eleventyNavigation:
  parent: going-further
  key: nam
  title: Neural Amp Modeler
  order: 1
---

# Neural Amp Modeler (NAM)

Neural Amp Modeler captures the behaviour of a real amplifier or pedal by training a neural network on how it responds to a known signal. The result is a `.nam` file that sounds like the thing it was trained on, including how it breaks up as you dig in. Thousands of community captures are free to download, and you can make your own on the device.

## What your hardware can run

NAM is the most CPU-hungry thing on the device.

NAM models are trained at a range of architecture sizes, and a lighter architecture costs a fraction of a heavier one to run while giving up some fidelity — especially in how the high end and the edge of breakup are reproduced. My observations have been as follows, when run without other plugins taking CPU:

| Hardware | Low-quality | High-quality |
|----------|----------------------|---------------------|
| v3 (Pi 5) | 8 simultaneously, no issue | Three, maybe four |
| v2 (Pi 3/4) | Up to four | Not successfully |

These are whole-device budgets, not per-chain ones: treat the numbers as a ceiling to stay well under, rather than a target. The practical consequence is that on v2, NAM introduces a cost you must spend deliberately. One amp capture, plus conventional plugins for everything else, will go further than four captures in a row.

If audio starts dropping out, you've run out of CPU. [Performance]({{ '/maintenance/performance/' | url }}) covers reading XRUN counts and raising the JACK period to buy headroom.

## Sample rate

NAM models are trained at a fixed sample rate, and 48 kHz is the standard. The pi-Stomp runs at 48 kHz, so community models load and run at the rate they were trained at with nothing to configure.

Capture enforces this. If JACK is running at any other rate, the capture refuses to start rather than producing a file that trains into a subtly wrong model.

## Loading NAM models

pi-Stomp ships with the NAM LV2 plugin pre-installed. Models are `.nam` files, and they belong in `/home/pistomp/data/user-files/NAM Models/`. MOD-UI lists that directory and no other, so a `.nam` file left at the root of `user-files` will not appear in the plugin's file browser. Upload via MOD-UI's file manager or SCP:

```bash
scp my-amp.nam "pistomp@pistomp.local:/home/pistomp/data/user-files/NAM Models/"
```

Subdirectories are fine — the browser walks them — so organising by pack or by amp works.

Once uploaded, the NAM plugin appears in MOD-UI's plugin browser. Drag it onto your pedalboard and select the model file from the plugin's parameter list.

The NAM plugin tile on the LCD uses a distinctive tri-color border (red, yellow, blue) and shows the model filename as a subtitle.

### Models are not stored in the pedalboard

Selecting a model writes a **symlink** into the pedalboard bundle, not a copy:

```
effect-21/Clean (G1 L0 B1 T1).nam -> ../../../user-files/NAM Models/Clean (G1 L0 B1 T1).nam
```

A bundle copied to another device by `git` or `tar` carries the link but not the file. The board loads and the plugin instantiates with no model. Copy the `.nam` files separately, to the same path, and check the licence first — see [Sharing a pedalboard]({{ '/using/pedalboards/#impulse-responses-and-nam-models' | url }}).

The stock [backup]({{ '/maintenance/backup-restore/' | url }}) covers all of `/home/pistomp/data/`, so both directories travel together and nothing needs doing. It is only moving a bundle on its own that loses the model.

## Capturing your own models

The **Capture** tile in the System Menu opens NAM Capture. It plays a test signal through your pedal or amp and records the result. You then train a NAM model from the recording on a computer.

This section describes the screen in versions after v3.4.2. Older versions show a different screen, where you set the In 2 gain yourself.

### What you need

- The pedal or amp to capture. For an amp, you also need a load box or a microphone with a preamp.
- A cable from **Out 2** to the input of the pedal or amp
- A cable from the pedal, load box, or preamp to **In 2**

The test signal (`T3K-sweep-v3.wav`) is part of the OS image. You need a guitar only for **Listen**.

Out 2 can drive a pedal or the front of an amp directly. A reamp box attenuates line level to instrument level and raises the source impedance. This gives a more standardized match, but it isn't required. If you capture a bare power amp or an FX return, that input expects line level. If Out 2 is too quiet for it, add a preamp.

### What happens to your pedalboard

NAM Capture disconnects your pedalboard from both outputs while it is open. This prevents a feedback loop through the pedal that you capture. **Out 1** plays the signal that comes back on In 2. To capture in silence, disconnect Out 1.

Your pedalboard, Input Gain, and Output Volume come back when you close the screen. If you change pedalboards, the screen closes and a capture in progress is cancelled.

### Make a capture

<img src="{{ '/assets/images/nam-ready.png' | url }}" alt="NAM Capture with levels set and Record selected" class="plugin-screenshot">

1. Connect the cables, then open the System Menu and select **Capture**.
2. Select **Name** and enter a name for the file.
3. Turn Tweak 3 to set **Out2**. This is how hard pi-Stomp drives the pedal.
4. Select **Set levels**. pi-Stomp plays the loudest parts of the test signal for a few seconds. It then sets the In 2 gain so that the recording peaks about 4 dB below clipping.
5. Select **Record**. The recording takes 3 minutes and 10 seconds.

If you change Out2, you must set the levels again.

On a HiFiBerry sound card, Out2 has no effect, because the card has no output volume control.

### Check the drive level by ear

<img src="{{ '/assets/images/nam-listen.png' | url }}" alt="NAM Capture — Listen" class="plugin-screenshot">

**Set levels** prevents clipping at In 2. It cannot tell you if Out 2 drives the pedal too hard. To hear this, connect a guitar to In 1 and select **Listen**. Your guitar goes through the pedal to Out 1, and you can turn Out2 while you play.

With Input Gain at 0 dB, an Out2 of −5 dB sends the guitar to the pedal at its original level. If you change one, change the other by the opposite amount: at an Input Gain of −3 dB, use −2 dB. This was measured on the IQaudIO codec.

### While it records

<img src="{{ '/assets/images/nam-recording.png' | url }}" alt="NAM Capture — recording" class="plugin-screenshot">

The screen does not change during the recording, because LCD updates add noise to the inputs. There is no progress bar. Do not touch the controls on the pedal or amp.

**Cancel** stops immediately and keeps no file.

### After the recording

<img src="{{ '/assets/images/nam-saved.png' | url }}" alt="NAM Capture — saved, with peak and noise levels" class="plugin-screenshot">

The screen shows the file name, the loudest peak, and the noise level that In 2 recorded while the test signal was silent.

The WAV file is in `/home/pistomp/data/user-files/Audio Recordings/`. If the name is already in use, pi-Stomp adds a number and keeps the older file. Copy the file to a computer and train it with the [NAM trainer](https://github.com/sdatkinson/neural-amp-modeler) or the [Tone3000 capture page](https://tone3000.com/capture).

### If it stops

<img src="{{ '/assets/images/nam-too-loud.png' | url }}" alt="NAM Capture — Too loud" class="plugin-screenshot">

A recording that stops early saves no file.

| Message | Cause | What to do |
|---------|-------|------------|
| **Too loud** | In 2 clips at the lowest gain that NAM Capture uses | Turn down the output of the pedal, load box, or preamp, then select **Retry** |
| **No signal** | Nothing comes back on In 2 | Make sure that the pedal is on and has power, and that the cables are in Out 2 and In 2 |
| **Clipped at** (time) | In 2 clipped during the recording | Select **Set levels**. If it happens again, turn down the output of the pedal |
| **Audio dropped out** | pi-Stomp did not process the audio in time, so the recording has a gap | Select **Retry**. If it happens again, load a pedalboard that uses less CPU |
| **Something went wrong** | The audio engine or the recorder failed. JACK at a rate other than 48 kHz also causes this | Make sure that the audio works and that JACK runs at 48 kHz, then try again |

## Free NAM resources

- **[Tone3000](https://www.tone3000.com/)** — thousands of free NAM models of amps, cabs, and pedals. Also provides the capture page for training your own models.
- **[Tone3000 Capture](https://tone3000.com/capture)** — upload your sweep WAV and train a NAM model in your browser (uses Google Colab).
- **[Neural Amp Modeler](https://github.com/sdatkinson/neural-amp-modeler)** — the original NAM project by Steven Atkinson. Open-source model training. The LV2 plugin and much of the surrounding tooling are maintained by Mike Oliphant.
- **[Tone Junkie](https://tonejunkie.com/)** — commercial and free NAM model packs.
- **[NAM Discord](https://discord.gg/neuralampmodeler)** — community for sharing models and troubleshooting captures.

## Reamping references

Background on levels and impedance when driving an amp or pedal from a line output:

- **[Sound On Sound — Can I 're-amp' a line-level signal?](https://www.soundonsound.com/sound-advice/q-can-re-amp-line-level-signal)**
- **[DIY Recording Equipment — How the LINE2AMP reamping box works (and why)](https://www.diyrecordingequipment.com/blogs/news/15851828-exactly-how-the-line2amp-reamping-box-works-and-why)**
- **[admiralbumblebee — Do you need a reamp box, or is a passive DI enough?](https://www.admiralbumblebee.com/music/2018/11/24/Do-you-need-a-Reamp-or-is-a-Passive-DI-enough.html)**
- **[Radial Engineering — How to Reamp for a perfect tone](https://www.radialeng.com/blog/how-to-reamp-for-a-perfect-tone)**
