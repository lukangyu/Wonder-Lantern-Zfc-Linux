import hashlib
import io
import struct
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

with (
    tempfile.TemporaryDirectory() as home,
    patch.object(Path, "home", return_value=Path(home)),
):
    import app


class OutputTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.name = app.allow(self.root)
        buf = io.BytesIO()
        with wave.open(buf, "wb") as f:
            f.setparams((1, 2, 8000, 0, "NONE", ""))
            f.writeframes(bytes(160))
        self.audio = buf.getvalue()

    def test_sound_and_overwrite(self):
        rel = "SHUTTER/4.WAV"
        app.write(self.name, rel, "", self.audio)
        self.assertTrue(app.scan(self.root, "ZFC")["sndSlots"][4])
        with self.assertRaises(ValueError):
            app.write(self.name, rel, "", self.audio)
        self.assertEqual((self.root / rel).read_bytes(), self.audio)

    def test_bad_paths(self):
        (self.root / "ZFC").symlink_to(self.root, target_is_directory=True)
        for path in [
            "../SHUTTER.WAV",
            "EG198581.BIN",
            "ZFC/WL.PATCH",
            "ZFC/LUT/LUT01.YF4",
            "Z30/LUT/LUT17.YF4",
        ]:
            with self.subTest(path=path), self.assertRaises(ValueError):
                app.target(self.root, path)

    def test_lut_integrity(self):
        data = bytearray(1024)
        struct.pack_into("<4sIII", data, 0, b"ZYF4", 1, 512, 0)
        data[96:100] = b"MP01"
        data[16:48] = hashlib.sha256(data[96:504]).digest()
        app.write(self.name, "ZFC/LUT/LUT16.YF4", "", data)
        self.assertEqual(app.scan(self.root, "ZFC")["lutSlots"][16]["mode"], "1K")
        data[110] ^= 1
        with self.assertRaises(ValueError):
            app.write(self.name, "ZFC/LUT/LUT15.YF4", "", data)

    def test_bad_sound(self):
        with self.assertRaises(ValueError):
            app.write(self.name, "SHUTTER.WAV", "", self.audio[:-2])
