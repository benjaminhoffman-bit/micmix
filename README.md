# MicMix by SILVADES

Talk, play music and fire off sounds into Discord through one microphone. MicMix mixes your mic (with voice isolation and a noise gate) with the sound of one app you pick, the way OBS's Application Audio Capture does, plus a soundboard. Game sounds, notifications and Discord itself stay out. A slider fades between your voice and the music, keybinds work from any app, games included, and MicMix keeps running from its icon by the clock.

![MicMix](docs/micmix.png)

Click its icon by the clock and a small panel pops up there, as Twinkle Tray's does: the voice/music slider, the level, Mute, Voice isolation and your first sounds. Double-click the icon for the full window.

![The tray panel](docs/flyout.png)

For Windows 10 (version 2004 or later) and Windows 11, and for Macs: macOS 14.2 or later (on macOS 11 to 14.1 everything but Music from works). On a Mac, MicMix lives in the menu bar; see [On a Mac](#on-a-mac).

## Install

### Windows

Press **Win+R**, paste this and press Enter:

```
powershell -ExecutionPolicy Bypass -c "irm https://raw.githubusercontent.com/benjaminhoffman-bit/micmix/main/install.ps1 | iex"
```

Or click **Code**, then **Download ZIP**, on this page, extract it, and double-click `Install.cmd`.

The installer:

- gets Python if this PC has none (from winget, else python.org). Nothing it does needs admin.
- puts MicMix in `%LOCALAPPDATA%\MicMix`, with Start menu and desktop shortcuts.
- opens VB-Audio's page for **VB-CABLE**, the free virtual audio cable MicMix sends its sound through, and waits while you install it. Download the driver pack, extract it, right-click `VBCABLE_Setup_x64.exe`, choose **Run as administrator** and click **Install Driver**. (MicMix doesn't bundle VB-CABLE; you get it straight from VB-Audio.)
- then puts your own speakers and mic back as Windows' defaults, because VB-CABLE's setup makes the cable the default. Finally it opens MicMix.

Run it again any time to update; your settings and sounds stay. If you closed it before VB-CABLE was in, run it again afterwards and it puts your devices back then.

### Mac

Open **Terminal** (in Applications, Utilities), paste this and press Return:

```
curl -fsSL https://raw.githubusercontent.com/benjaminhoffman-bit/micmix/main/install.sh | bash
```

Or download the ZIP from this page, and in Terminal run `bash install.sh` in its folder.

The installer:

- gets MicMix its own Python (python-build-standalone, checked against its published checksum) and puts it, with MicMix, in `~/Library/Application Support/MicMix`. Nothing it does needs your password.
- makes **MicMix.app** in your Applications folder (`~/Applications`), so it's in Launchpad and Spotlight.
- opens Existential Audio's page for **BlackHole**, the free virtual audio cable MicMix sends its sound through on a Mac, and waits while you install it: get **BlackHole 2ch** and open its installer (it asks for your Mac's password, because it adds a driver). With Homebrew, `brew install blackhole-2ch` does the same. MicMix doesn't bundle BlackHole; you get it from Existential Audio. VB-Audio's VB-Cable for Mac works too.
- then opens MicMix. The first time, macOS asks whether MicMix may use your microphone, and later whether it may record other apps' sound (for Music from): allow both.

Run it again any time to update; your settings, sounds and those permissions stay.

## Set up Discord (once)

In Discord, open **User Settings**, then **Voice & Video**:

- **Input Device:** CABLE Output (VB-Audio Virtual Cable). On a Mac: BlackHole 2ch.
- **Input Profile:** Custom. The settings below only show up under Custom.
- **Noise Suppression:** None. **Echo Cancellation:** off. **Automatic Gain Control:** off. All three chop up music.
- **Input Sensitivity:** turn off "Automatically determine input sensitivity" and drag the slider to the far left. Otherwise quiet parts of songs cut out.

## Use

- **Microphone:** the mic you talk into. If you use NVIDIA Broadcast, you can pick its mic instead to keep its noise removal on your voice.
- **Music from:** the app your music plays in. Only that app goes in. A browser goes in with all its tabs, so don't pick the browser you run Discord in. The list shows apps that have sound open, as Windows' volume mixer does, so start playing if yours is missing. Below the apps are whole output devices, which take everything playing on that device (like OBS's Desktop Audio). If you pick one, keep Discord's output on a different device, or people hear themselves echo back.
- **Send to:** CABLE Input. MicMix picks it by itself once VB-CABLE is installed.
- **Hear sounds on:** where you hear your own soundboard. Windows default is your normal speakers or headphones; Off sends the sounds to Discord only. If Music from is a whole device, pick a different one here (a headset's second output, say), or your sounds would go into the mix twice and MicMix keeps them out of your ears.
- **Slider:** left is voice only, the middle is both at full, and right is music only. Music under your voice usually sits around 10 to 20%. Click anywhere on a slider to put it there, then drag on if you like. The arrow keys move a selected slider 1% at a time, or 10% with Ctrl.
- **Level:** what Discord gets: your voice, the music and your sounds together. If it keeps touching the right end, the sound distorts, so turn the music or the soundboard down.
- **Voice isolation:** opens your mic the way speech apps do, so Windows can clean it up with its own noise removal (Voice Clarity on recent Windows 11, or your mic driver's). Not every PC has either, and Windows doesn't say which happened. To check, stay quiet with some room noise (a fan, typing) and watch the bar under the noise gate, then tick Voice isolation. If the bar drops, it's working; if not, leave it off. If Windows refuses the mic this way outright, MicMix says so and uses the plain mic.
- **Noise gate:** mutes your mic between words, so keyboard clicks and room noise stay out. The bar under the gate's slider is your mic's level. Drag the gate just above where that bar sits while you're quiet. The bar turns grey while the gate is shut. All the way left turns the gate off.
- **Mute mic:** silences your voice. Music and sounds keep playing.
- **Soundboard:** click **Add sounds…** (MP3, WAV, M4A, WMA, FLAC; up to 10 minutes each) or drop files into the folder that **Open folder** shows. Click a pad to play it into your mic. With many sounds, type part of a name in **Find** to narrow the pads; Enter plays the first one and Esc clears it. Sounds up to 30 seconds are brought to one loudness, so a quiet clip and a blaring one land alike (longer ones, songs, play as they are). The panel by the clock shows the sounds you played last. The slider next to Soundboard sets their volume, and **Stop sounds** silences them.
- **Keybinds…:** set keys for mute, music on or off, music up and down (5% steps; up stops once music is full), stop sounds, and each sound. Click **Set**, then press the keys. Keys that type (letters, digits, Space) need Ctrl or Alt with them; F1 to F24 and the number pad work alone. Keybinds work in any app, games included. A key another app already holds shows "(another app has it)".
- **Closing the window** keeps MicMix running from its icon in the notification area, by the clock. Windows hides new icons at first: click the **^** arrow by the clock to find it, and drag it next to the clock to keep it in sight. Click the icon for the pop-up panel (click away, press Esc, or click the icon again to close it). Its **Open MicMix** button, or a double-click on the icon, opens the full window. Right-click the icon to mute your mic, stop sounds, or **Quit MicMix**. Opening MicMix from the Start menu also brings the full window back.
- **Taskbar:** MicMix shows up as its own app. To keep it there, right-click its taskbar button while it's open and choose **Pin to taskbar**.
- **Stop:** right-click the MicMix icon by the clock (under **^** if it's hidden) and choose **Quit MicMix**. Discord then hears silence, so for calls without MicMix, set Discord's Input Device back to your real mic.

MicMix saves your picks and keybinds in `micmix.json` and your sounds in `sounds\`, next to the app. If the music app isn't running yet, or closes, MicMix keeps sending your voice, says so in its status line, and takes the music in again a second or two after the app starts. It also follows your devices: plug a headset in or out, or change Windows' default device, and MicMix opens the right ones again within a second.

## Troubleshooting

- **No music in Discord.** Check that the app is playing. Turn off "exclusive mode" if your music app has it (TIDAL and foobar2000 do): it bypasses the Windows mixer, so nothing can capture the sound.
- **No sound on your PC since installing VB-CABLE, or the music echoes in Discord.** Windows is playing into the cable. Press **Win+R**, type `mmsys.cpl` and press Enter. Right-click your real headphones or speakers, then choose **Set as Default Device** and **Set as Default Communication Device**. Do the same for your mic on the Recording tab.
- **"...would loop into itself."** The cable became one of your Windows default devices. Fix it the same way.
- **Discord hears nothing.** Discord's Input Device must be CABLE Output, and MicMix must be running.
- **The bar under the noise gate never moves when you talk, or the status line starts with "Microphone:".** Windows may be keeping apps off your mic. Open Settings, then Privacy & security, then Microphone (on Windows 10: Settings, Privacy, Microphone), and turn on Microphone access, Let apps access your microphone, and Let desktop apps access your microphone. Then pick your mic again under Microphone.
- **A sound won't play.** MicMix uses Windows' own decoders. Windows "N" editions need Microsoft's Media Feature Pack for them.
- **MicMix doesn't open.** It shows a message saying why. If it doesn't help, open an issue on this page with that text.

On a Mac:

- **No music in Discord.** Check that the app is playing, and that macOS lets MicMix record other apps: System Settings, Privacy & Security, Screen & System Audio Recording, then turn on MicMix under **System Audio Recording Only**. When that's the problem, the status line says so; click it to go there.
- **The bar under the noise gate never moves, or the status line starts with "Microphone:".** System Settings, Privacy & Security, Microphone: turn on MicMix. Click the status line to go there.
- **Discord hears nothing.** Discord's Input Device must be BlackHole 2ch, MicMix must be running, and Discord needs the mic permission too (Privacy & Security, Microphone, Discord).
- **No sound on your Mac, or the music echoes in Discord.** Your Mac is playing into BlackHole: System Settings, Sound, Output: pick your headphones or speakers. Under Input, pick your real mic.

Your voice reaches Discord about 120 ms later than it would directly. That's buffering that keeps it from crackling.

## On a Mac

Everything above works the same, with these differences:

- **Menu bar:** MicMix's icon, the SD mark, sits in the menu bar at the top right. Click it for the panel, right-click it (or Control-click) to mute your mic, stop sounds or **Quit MicMix**. The icon dims while your mic is muted.
- **Closing the window** (or **⌘W**) keeps MicMix running from its menu bar icon, and it leaves the Dock until you open the window again. Opening MicMix again from Launchpad, Spotlight or Applications brings the window back. **⌘Q** quits, **⌘,** opens Keybinds.
- **Microphone:** with AirPods or another Bluetooth headset, pick your Mac's own mic (MacBook Pro Microphone, say). Using the headset's mic turns it into a phone-call headset, and everything you hear on it gets that thin sound. The status line reminds you.
- **Music from:** the apps macOS has a sound connection for, as on Windows; start playing if yours is missing. A browser goes in with all its tabs, and Safari's sound is found too. **All apps (not Discord)** takes every app's sound except Discord's and MicMix's own, like OBS's Desktop Audio but without the echo. It needs macOS 14.2 or later.
- **Send to:** BlackHole 2ch. MicMix picks it by itself once it's installed.
- **Voice isolation:** turns on macOS's voice processing for your mic, and macOS shows its **Mic Mode** choices: pick **Voice Isolation** (later: Control Center, Mic Mode). To check it, stay quiet with some room noise and watch the bar under the noise gate, as on Windows. While it's on, macOS counts MicMix as a call and turns other apps down a little; MicMix asks for the least. In Discord, leave Mic Mode on Standard, or it takes the music out too.
- **Keybinds:** keys that type need ⌃, ⌥ or ⌘ with them; F1 to F20 and the number pad work alone. On a MacBook keyboard, hold **fn** for the F-keys (or turn on "Use F1, F2, etc. keys as standard function keys" in System Settings, Keyboard). They need no permission.
- **Sounds:** MP3, WAV, AIFF, M4A, FLAC and CAF.
- **Your files:** settings in `micmix.json` and sounds in `sounds/`, both in `~/Library/Application Support/MicMix` (Open folder shows it).
- **Start at login:** System Settings, General, Login Items: click **+** and pick MicMix.

## Uninstall

Start menu, then **Uninstall MicMix**. It asks whether to keep your sounds and settings. VB-CABLE stays installed: to remove it too, run its setup again and choose **Remove Driver**.

On a Mac, in Terminal: `bash ~/Library/Application\ Support/MicMix/install.sh --uninstall`. It asks whether to keep your sounds and settings (if not, it also clears MicMix's permissions). BlackHole stays installed: to remove it too, follow Existential Audio's uninstall steps.

## Test

Open the MicMix folder (`%LOCALAPPDATA%\MicMix`) in File Explorer, type `cmd` in the address bar and press Enter, then run `py -m unittest test_micmix` to check the mixing math.

On a Mac, in Terminal: `cd ~/Library/Application\ Support/MicMix && python/bin/python3 -m unittest test_micmix`.

MicMix.app's program is `assets/MicMix-launcher`, built from `assets/launcher.c` (the build command is at its top). It runs MicMix's Python inside the app, so macOS shows MicMix in the Dock and asks for its permissions as MicMix, not as Python.

## License

Free to use, rights kept: see [LICENSE.txt](LICENSE.txt). The SILVADES name and SD mark are SilvaDes LLC's. The Oxanium and IBM Plex Mono fonts in `assets\fonts` are under the SIL Open Font License, whose texts sit beside them. VB-CABLE is VB-Audio's software and BlackHole is Existential Audio's, each under its own terms. MicMix doesn't include or install either; you get them from their makers. On a Mac, MicMix's Python comes from python-build-standalone, under Python's own license.
