from pathlib import Path
import tempfile
import unittest
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from asset_inventory import audit,markdown

class AssetTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        for directory in ("assets","assets/design","assets/.git","public","outside"):
            (self.root/directory).mkdir(parents=True,exist_ok=True)
    def write(self,relative,body):
        (self.root/relative).write_bytes(body)
    def test_exact_and_name_groups(self):
        self.write("assets/a.PNG",b"x")
        self.write("public/b.png",b"x")
        self.write("assets/design/A.webp",b"y")
        self.write("assets/f.txt",b"x")
        self.write("assets/.git/q.png",b"x")
        self.write("outside/c.png",b"x")
        result=audit(self.root,["assets","public"])
        self.assertEqual(result["files"],3)
        self.assertEqual(result["exact"],[["assets/a.PNG","public/b.png"]])
        self.assertEqual(result["similar_names"],[["assets/a.PNG","assets/design/A.webp"]])
        self.assertIn("Aucune suppression automatique autorisée",markdown(result))
    def test_limits_and_extension(self):
        self.write("assets/a.png",b"large")
        self.write("public/A.PNG",b"large")
        self.write("public/other.json",b"x")
        result=audit(self.root,["assets","public"],extensions=[".PNG"],max_hash_bytes=2)
        self.assertEqual(result["files"],2)
        self.assertEqual(result["exact"],[])
        self.assertEqual(result["similar_names"],[["assets/a.png","public/A.PNG"]])
    def test_invalid_sources(self):
        for sources in ([],[".."],["."],[self.root.resolve()],["missing"],["assets","assets/design"],["assets","assets"],["assets/.git"]):
            with self.subTest(sources=sources),self.assertRaises(ValueError):
                audit(self.root,sources)
    def test_no_symlink_traversal(self):
        self.write("outside/a.png",b"x")
        try:
            (self.root/"assets/link.png").symlink_to(self.root/"outside/a.png")
            (self.root/"assets/linked").symlink_to(self.root/"outside",target_is_directory=True)
        except (OSError,NotImplementedError):
            self.skipTest("symlinks unavailable")
        self.assertEqual(audit(self.root,["assets"])["files"],0)
        with self.assertRaises(ValueError): audit(self.root,["assets/linked"])

if __name__=="__main__": unittest.main()
