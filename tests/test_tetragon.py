import importlib.util
import pathlib
import unittest

ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("tetragon", ROOT/"tools/decode-tetragon.py")
decoder=importlib.util.module_from_spec(spec)
spec.loader.exec_module(decoder)

class TetragonTests(unittest.TestCase):
    def test_exact_original(self):
        first, payload=decoder.decode((ROOT/"original/TYO-CrStarWays").read_bytes())
        self.assertEqual(len(first), 27841)
        self.assertEqual(len(payload), 393216)
        self.assertEqual(payload[0x50000:0x53480], (ROOT/"assets/display/scroll-font-planes.bin").read_bytes())
        self.assertIn(b"28 FEB 1988",payload[0x83bc:0x8550])

    def test_unsupported(self):
        with self.assertRaises(ValueError):
            decoder.decode(b"invalid")

    def test_rle(self):
        self.assertEqual(decoder.unpack_rle(b"A%\x00%\x03B",8),b"A%BBBBBB")
        for data,size in [(b"%",1),(b"%\x03",1),(b"%\x03B",2),(b"A",2)]:
            with self.assertRaises(ValueError):
                decoder.unpack_rle(data,size)

    def test_truncated_bitstream(self):
        with self.assertRaises(ValueError):
            decoder.unpack_backwards(b"\0"*4,1)

    def test_editable_text(self):
        text=(ROOT/"assets/scrolltext.txt").read_bytes()
        self.assertTrue(text)
        self.assertTrue(all(32<=c<=91 for c in text))

if __name__=="__main__":
    unittest.main()
