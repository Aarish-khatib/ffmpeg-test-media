import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from generate import generate

CLI = Path(__file__).resolve().with_name('generate.py')


class FixtureTests(unittest.TestCase):
    def run_cli(self, path, *args):
        return subprocess.run([sys.executable, str(CLI), str(path), *args],
                              capture_output=True, text=True, timeout=30)

    def test_generate_and_preserve(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'test clip.mp4'
            result = self.run_cli(path)
            self.assertEqual(result.returncode, 0, result.stderr)
            probe = json.loads(subprocess.check_output([
                'ffprobe', '-v', 'error', '-show_streams', '-show_format',
                '-of', 'json', str(path)], text=True, timeout=30))
            streams = {s['codec_type']: s for s in probe['streams']}
            video = streams['video']
            self.assertEqual((video['codec_name'], video['width'], video['height']),
                             ('h264', 320, 240))
            self.assertEqual(streams['audio']['codec_name'], 'aac')
            self.assertAlmostEqual(float(probe['format']['duration']), 2, places=2)
            original = path.read_bytes()
            result = self.run_cli(path)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn('already exists', result.stderr)
            self.assertEqual(path.read_bytes(), original)

    def test_invalid_extension(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'clip.txt'
            result = self.run_cli(path)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertFalse(path.exists())

    def test_generate_longer_fixture(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'long clip.mp4'
            result = self.run_cli(path, '--seconds', '8')
            self.assertEqual(result.returncode, 0, result.stderr)
            duration = subprocess.check_output([
                'ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                '-of', 'csv=p=0', str(path)], text=True, timeout=30)
            self.assertAlmostEqual(float(duration), 8, places=2)

    def test_reject_zero_duration(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'clip.mp4'
            result = self.run_cli(path, '--seconds', '0')
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn('positive whole number', result.stderr)
            self.assertFalse(path.exists())

    def test_failed_encode_cleans_up(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'clip.mp4'

            def fail(command, *, check):
                Path(command[-1]).write_bytes(b'partial data')
                raise subprocess.CalledProcessError(1, command)

            with patch('generate.subprocess.run', side_effect=fail):
                with self.assertRaises(subprocess.CalledProcessError):
                    generate(output)
            self.assertEqual(list(Path(directory).iterdir()), [])


if __name__ == '__main__':
    unittest.main()
