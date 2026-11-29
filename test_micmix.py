"""MicMix's math and the choices around it, without any device. From this folder: py -m unittest test_micmix
(on a Mac: python/bin/python3 -m unittest test_micmix)"""
import importlib.machinery
import importlib.util
import sys
import tempfile
import time
import unittest
from array import array
from pathlib import Path
from unittest import mock

import audio

try:
    import micmix  # micmix.pyw: Windows imports .pyw sources
except ModuleNotFoundError:  # macOS imports .py only: load it by its path
    _loader = importlib.machinery.SourceFileLoader("micmix", str(Path(__file__).with_name("micmix.pyw")))
    micmix = importlib.util.module_from_spec(importlib.util.spec_from_loader("micmix", _loader))
    _loader.exec_module(micmix)
MAC = sys.platform == "darwin"


def block(*samples: int) -> bytes:
    return array("h", samples).tobytes()


class Mixing(unittest.TestCase):
    def test_slider(self):
        self.assertEqual(audio.gains(0), (1, 0))  # voice only
        self.assertEqual(audio.gains(0.25), (1, 0.25))
        self.assertEqual(audio.gains(0.5), (1, 1))  # both full
        self.assertEqual(audio.gains(1), (0, 1))  # music only

    def test_mix_clips_instead_of_wrapping(self):
        voice, music = block(30000, -30000, 1000, 0), block(30000, -30000, 0, -1000)
        self.assertEqual(array("h", audio.mix((voice, 1, 1), (music, 1, 1))).tolist(), [32767, -32768, 1000, -1000])
        self.assertEqual(audio.mix((voice, 1, 1), (music, 0, 0)), voice)
        self.assertEqual(array("h", audio.mix((voice, 0.5, 0.5))).tolist(), [15000, -15000, 500, 0])

    def test_level_brings_sounds_to_one_loudness(self):
        rms = lambda pcm: (sum(s * s for s in array("h", pcm)) / (len(pcm) // 2)) ** 0.5  # noqa: E731
        quiet, blaring = block(*[1000, -1000] * 500), block(*[32767, -32768] * 500)
        for pcm in (quiet, blaring):
            self.assertAlmostEqual(rms(audio.level(pcm)), audio.LEVEL_RMS, delta=2)
        spiky = audio.level(block(30000, *[400, -400] * 500))  # its peak holds it back: never past full scale
        self.assertEqual(max(array("h", spiky)), 32767)
        self.assertLess(rms(spiky), audio.LEVEL_RMS)
        for same in (b"", bytes(400), block(*[100, -100] * 50), bytes(audio.LEVEL_MOST + 4)):  # silence; a song
            self.assertIs(audio.level(same), same)

    def test_mix_fades_across_the_block(self):
        flat = block(*[16384] * 8)  # 4 stereo frames: the gain steps once per frame
        self.assertEqual(array("h", audio.mix((flat, 1.0, 0.0))).tolist(),
                         [16384, 16384, 12288, 12288, 8192, 8192, 4096, 4096])

    def test_gate_holds_then_fades_out(self):
        gate, loud, quiet = audio.Gate(), 10000, 10  # about -10 and -70 dBFS
        self.assertEqual(gate.step(loud, -40), (1.0, 1.0))
        for _ in range(audio.GATE_HOLD):
            self.assertEqual(gate.step(quiet, -40), (1.0, 1.0))  # held open: word endings stay
        self.assertEqual(gate.step(quiet, -40), (1.0, 0.8))  # then a fade, not a cut
        for _ in range(4):
            gate.step(quiet, -40)
        self.assertEqual(gate.gain, 0.0)
        self.assertEqual(gate.step(quiet, None), (1.0, 1.0))  # off: always open

    def test_soundboard_plays_at_its_volume_then_stops(self):
        s, playing = audio.shared_state(), []
        s.board = 0.5
        clip = block(*[1000] * (audio.BLOCK // 2 + 2))  # one block and two samples
        s.clips.put(clip)
        self.assertEqual(array("h", audio.Engine.sounds(playing, s))[0], 500)
        self.assertEqual(array("h", audio.Engine.sounds(playing, s))[:3].tolist(), [500, 500, 0])  # the tail, padded
        self.assertIsNone(audio.Engine.sounds(playing, s))  # finished
        s.clips.put(clip)
        s.clips.put(audio.STOP)
        self.assertIsNone(audio.Engine.sounds(playing, s))  # Stop sounds silences everything
        s.clips.put(clip)
        audio.Engine.sounds(playing, s)
        s.clips.put(audio.STOP)  # mid-play: one block that fades to nothing, so it doesn't click
        faded = array("h", audio.Engine.sounds(playing, s))
        self.assertEqual((faded[0], faded[-1]), (500, 0))
        self.assertIsNone(audio.Engine.sounds(playing, s))


class Choices(unittest.TestCase):
    @unittest.skipUnless(audio.WINDOWS, "Windows' process trees")
    def test_app_pid_prefers_the_tree_with_sound(self):
        procs = {1: ("explorer.exe", 0), 10: ("App.exe", 1), 11: ("App.exe", 10),  # two separate App trees
                 20: ("App.exe", 1), 21: ("App.exe", 20)}
        with mock.patch.object(audio, "processes", return_value=procs):
            with mock.patch.object(audio, "session_pids", return_value={21}):
                self.assertEqual(audio.app_pid("APP.EXE"), 20)  # the tree that plays, whatever the case
            with mock.patch.object(audio, "session_pids", return_value=set()):
                self.assertEqual(audio.app_pid("app.exe"), 10)  # none plays: the first top process
        self.assertTrue(audio.is_app("WINWORD.EXE"))
        self.assertFalse(audio.is_app("Headphones (Headset)"))

    def test_voice_survives_the_music_failing(self):
        sent, reads, opened = [], iter([bytes(audio.BLOCK)] * 3), []

        class FakeDevice:
            def __init__(self, *_):
                pass

            def read(self):
                time.sleep(0.0005)  # time for the engine's look for the app, on its own thread
                return next(reads)  # three blocks, then StopIteration ends the engine

            def write(self, data):
                sent.append(data)

            def close(self):
                pass

        def no_music(source):
            raise OSError(f"Music from: {source} isn't running")

        def late_music(source, pid=None):  # not running at first, then started
            opened.append(pid)
            if len(opened) == 1:
                no_music(source)
            return mock.Mock(block=lambda: bytes(audio.BLOCK))

        with mock.patch.multiple(audio, Mic=FakeDevice, Speaker=FakeDevice, Loopback=no_music,
                                 devices=lambda io: ["Mic"]):
            engine = audio.Engine(audio.shared_state(), 0, 1, "Spotify.exe", None)
            engine.join(2)
            self.assertEqual(len(sent), 3)  # the voice kept going
            self.assertIn("your mic only", engine.warning)
            reads = iter([bytes(audio.BLOCK)] * 3)
            engine = audio.Engine(audio.shared_state(), 0, 1, 1, None)  # Music from = Send to: it'd loop
            engine.join(2)
            self.assertEqual(len(sent), 6)  # the voice still goes, without the music
            self.assertIn("loop", engine.warning)
            reads = iter([bytes(audio.BLOCK)] * 201)
            with mock.patch.object(audio, "Loopback", late_music), mock.patch.object(audio, "app_pid", lambda exe: 42):
                engine = audio.Engine(audio.shared_state(), 0, 1, "Spotify.exe", None)
                engine.join(5)
            self.assertEqual((opened, engine.warning), ([None, 42], ""))  # found a few s later; the status says so

    def test_bad_settings_are_kept_aside(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(micmix, "SETTINGS",
                                                                         Path(folder) / "micmix.json"):
            micmix.SETTINGS.write_text('{"fade": 0.4}', encoding="utf-8-sig")  # with a BOM, as Notepad saves
            self.assertEqual(micmix.load(), {"fade": 0.4})
            micmix.SETTINGS.write_text('{"fade": 0.4,}', encoding="utf-8")  # one comma too many
            self.assertEqual(micmix.load(), {})
            self.assertTrue((Path(folder) / "micmix.json.bad").is_file())  # not saved over

    def test_brand_assets_ship(self):
        for name in ("micmix.ico", "sd-28.png", "sd-40.png", "sd-56.png", "fonts/Oxanium.ttf", "fonts/OFL-Oxanium.txt",
                     "fonts/IBMPlexMono-400.ttf", "fonts/IBMPlexMono-700.ttf", "fonts/OFL-IBM-Plex.txt",
                     "micmix.icns", "Info.plist", "MicMix-launcher", "launcher.c"):  # the last four: MicMix.app
            self.assertTrue((micmix.ASSETS / name).is_file(), name)

    def test_cables_on_both(self):
        for name in ("CABLE Input (VB-Audio Virtual C", "Speakers (VB-Audio Virtual Cable)", "BlackHole 2ch", "VB-Cable"):
            self.assertTrue(audio.is_cable(name), name)
        self.assertFalse(audio.is_cable("MacBook Pro Speakers"))


@unittest.skipUnless(MAC, "macOS only")
class Mac(unittest.TestCase):
    def test_helpers_count_as_their_app(self):
        import mac
        chrome = "/Applications/Google Chrome.app/Contents/Frameworks/Google Chrome Framework.framework/Helpers/" \
                 "Google Chrome Helper.app/Contents/MacOS/Google Chrome Helper"
        self.assertEqual(mac.bundle(chrome), "/Applications/Google Chrome.app")
        self.assertEqual(mac.bundle("/usr/sbin/coreaudiod"), "")  # a part of macOS: never offered
        self.assertTrue(mac.listed(1, "/Applications/Spotify.app"))
        for path in ("/Applications/Discord.app", "/System/Library/CoreServices/ControlCenter.app", ""):
            self.assertFalse(mac.listed(1, path), path)
        self.assertTrue(mac.is_app("Spotify.app") and mac.is_app(mac.ALL_APPS) and not mac.is_app("BlackHole 2ch"))

    def test_music_follows_the_apps_processes(self):
        import mac
        me = mac.os.getpid()
        procs = [[(1, 10, "/Applications/Spotify.app"), (2, 20, "/Applications/Discord.app"), (3, me, "")]]

        class FakeTap:
            made = []

            def __init__(self, processes, everything):
                self.processes, self.everything, self.closed = processes, everything, False
                FakeTap.made.append(self)

            @staticmethod
            def take():
                return bytes(audio.BLOCK)

            def close(self):
                self.closed = True
        with mock.patch.multiple(mac, Tap=FakeTap, sound_processes=lambda: procs[0], capture_access=lambda: 0):
            music = mac.Loopback("Spotify.app")
            self.assertEqual(music.processes, {1})
            self.assertEqual(mac.Loopback(mac.ALL_APPS).processes, {2, 3})  # every app but Discord and MicMix
            procs[0] = procs[0] + [(4, 11, "/Applications/Spotify.app")]  # its player started a helper
            music.look()
            music.block()
            self.assertEqual((music.tap.processes, FakeTap.made[0].closed), ({1, 4}, True))  # swapped in, old one gone
            procs[0] = [p for p in procs[0] if "Spotify" not in p[2]]  # quit
            music.look()
            with self.assertRaisesRegex(OSError, "closed"):
                music.block()
            with self.assertRaisesRegex(OSError, "isn't running"):
                mac.Loopback("Spotify.app")

    def test_voice_processing_devices_dont_count(self):
        import mac
        devices = {101: ("Mic", "mic", [10], []), 102: ("Speakers", "spk", [], [20])}  # (1 is the system)

        def prop(obj, selector, kind=None, scope=None, qualifier=None):
            if obj == mac.SYSTEM:
                return list(devices)
            name, uid, ins, outs = devices[obj]
            return {"lnam": name, "uid ": uid, "hidn": 0,
                    "stm#": ins if scope == mac.INPUT else outs}[selector]
        with mock.patch.object(mac, "prop", prop):
            calm = (mac.devices("waveIn"), mac.devices("waveOut"))
            self.assertEqual(calm, (["Mic"], ["Speakers"]))
            mac.QUIET.append(mac.snapshot())  # voice processing starts: its device, and an echo input on the speakers
            devices[103], devices[102] = ("VPAUAggregateAudioDevice-0x1", "vp", [30], [31]), ("Speakers", "spk", [21], [20])
            try:
                self.assertEqual((mac.devices("waveIn"), mac.devices("waveOut")), calm)  # nothing to start again for
            finally:
                mac.QUIET.clear()
            self.assertEqual(mac.devices("waveIn"), ["Mic", "Speakers", "VPAUAggregateAudioDevice-0x1"])  # (its end)

    def test_decodes_a_mac_sound(self):
        pcm = audio.decode("/System/Library/Sounds/Glass.aiff")  # on every Mac
        self.assertEqual(len(pcm) % 4, 0)
        self.assertGreater(len(pcm), audio.RATE * 4)  # over a second of 48 kHz 16-bit stereo
        self.assertGreater(audio.peak(pcm), 1000)


if __name__ == "__main__":
    unittest.main()
