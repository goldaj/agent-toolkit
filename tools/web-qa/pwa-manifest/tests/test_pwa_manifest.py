import struct
import tempfile
from pathlib import Path
import unittest
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pwa_manifest import manifest_contract,png_dimensions,check_png,PNG_SIGNATURE

def header(w,h):
    return PNG_SIGNATURE+struct.pack(">I4sIIBBBBBI",13,b"IHDR",w,h,8,2,0,0,0,0)

class ManifestTests(unittest.TestCase):
    def test_literal_colors_and_icons(self):
        data={"theme_color":"#ABCD99","background_color":"#ffffff","icons":[{"src":"/icon.svg","sizes":"any"},{"src":"/icon.png"}]}
        manifest_contract(data,theme_color="#abcd99",background_color="#FFFFFF",required_icons=[("/icon.svg","any"),("/icon.png",None)])
        for kw in (dict(theme_color="#ffffff"),dict(required_icons=[("/icon.svg","192x192")]),dict(required_icons=[("/missing.png",None)])):
            with self.assertRaises(ValueError): manifest_contract(data,**kw)
    def test_bad_structure(self):
        for data in ([],{"icons": [1]},{"icons": "any"},{}):
            with self.subTest(data=data),self.assertRaises(ValueError):
                manifest_contract(data,required_icons=[("/a.svg","any")])
    def test_png_header_dimensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"icon.png"
            p.write_bytes(header(192,512))
            self.assertEqual(png_dimensions(p),(192,512))
            check_png(p,192,512)
            with self.assertRaises(ValueError): check_png(p,192,192)
            for bad in (b"",PNG_SIGNATURE,header(0,192),header(2**31,512),b"bad"+header(2,2)):
                p.write_bytes(bad)
                with self.assertRaises(ValueError): png_dimensions(p)

if __name__=="__main__": unittest.main()
