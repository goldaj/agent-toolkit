"""Synthetic fixtures only: real ZIPs and Node parsing, fake Android tool output."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import apk_release_check as apk
import android_source_check as source
import webview_qa as web
import embedded_js_check as embedded


class ApkTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.current = self.root / "current.apk"
        self.previous = self.root / "old.apk"
        with zipfile.ZipFile(self.current, "w") as archive:
            archive.writestr("assets/sample.txt", b"fixture")
        self.profile = {"package":"org.example.fixture", "version_code":2, "version_name":"2.0",
                        "launchers":["org.example.fixture.Main"], "required_permissions":["android.permission.INTERNET"],
                        "forbidden_permissions":["android.permission.RECORD_AUDIO"],
                        "require_non_debuggable":True, "required_files":["assets/sample.txt"],
                        "sha256":{"assets/sample.txt":hashlib.sha256(b"fixture").hexdigest()}}
        self.signer = "a" * 64
        self.old_signer = self.signer
        self.debuggable = False
        self.commands = []

    def runner(self, folder, tool, *args):
        self.commands.append((tool, args))
        if tool == "apksigner":
            digest = self.old_signer if args[-1] == self.previous else self.signer
            return "Signer #1 certificate SHA-256 digest: " + digest
        if tool == "aapt" and args[1] == "badging":
            code, version = (1,"1.0") if args[-1] == self.previous else (2,"2.0")
            return (f"package: name='org.example.fixture' versionCode='{code}' versionName='{version}'\n"
                    "launchable-activity: name='org.example.fixture.Main'\n"
                    "uses-permission: name='android.permission.INTERNET'\n"
                    + ("application-debuggable\n" if self.debuggable else ""))
        if tool == "zipalign":
            return ""
        if tool == "aapt":
            return "fixture manifest"
        raise AssertionError("Unexpected tool invocation")

    def test_artifact_and_update(self):
        report = apk.check(self.current,self.root,self.profile,self.previous,self.runner)
        self.assertTrue(report["passed"])
        self.assertTrue(report["update_checked"])
        self.assertNotIn(self.signer,json.dumps(report))
        self.assertIn(("zipalign",("-c","-P","16","4",self.current)),self.commands)

    def test_wrong_signer_and_version(self):
        self.old_signer = "b" * 64
        with self.assertRaisesRegex(ValueError,"signer"):
            apk.check(self.current,self.root,self.profile,self.previous,self.runner)
        self.profile["version_code"] = 3
        with self.assertRaisesRegex(ValueError,"version"):
            apk.check(self.current,self.root,self.profile,None,self.runner)

    def test_permission_debug_and_manifest(self):
        self.profile["required_permissions"] = ["android.permission.CAMERA"]
        with self.assertRaisesRegex(ValueError,"permission"):
            apk.check(self.current,self.root,self.profile,None,self.runner)
        self.profile["required_permissions"] = []
        self.debuggable = True
        with self.assertRaisesRegex(ValueError,"Debuggable"):
            apk.check(self.current,self.root,self.profile,None,self.runner)
        self.debuggable = False
        self.profile["manifest_required"] = ["fixture manifest"]
        self.assertTrue(apk.check(self.current,self.root,self.profile,None,self.runner)["passed"])

    def test_integrity(self):
        self.profile["sha256"]["assets/sample.txt"] = "0"*64
        with self.assertRaisesRegex(ValueError,"digest"):
            apk.verify_archive(self.current,self.profile)
        self.profile["sha256"] = {}
        self.profile["forbidden_globs"] = ["assets/*.txt"]
        with self.assertRaisesRegex(ValueError,"Forbidden"):
            apk.verify_archive(self.current,self.profile)

    def test_badging_single_signer_and_package(self):
        with self.assertRaisesRegex(ValueError,"signer"):
            apk.parse_metadata("", "", "org.example.fixture")
        with self.assertRaisesRegex(ValueError,"package"):
            apk.parse_metadata("Signer #1 certificate SHA-256 digest: "+self.signer,
                               "package: name='org.example.other' versionCode='1' versionName='1.0'","org.example.fixture")


class SourceTests(unittest.TestCase):
    def test_literal_profile(self):
        profile={"gradle_required":["compileSdk 35","versionCode 2"],
                 "gradle_minimum_counts":{"fixture":2},"manifest_forbidden":["bad-marker"]}
        self.assertEqual(source.check("compileSdk 35\nversionCode 2\nfixture fixture","<manifest/>",profile),[])
        self.assertEqual(len(source.check("fixture","bad-marker",profile)),4)

    def test_empty_profile(self):
        with self.assertRaises(ValueError):
            source.check("","",{})


class WebTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root/"js").mkdir()
        (self.root/"img").mkdir()
        (self.root/"audio").mkdir()
        (self.root/"img"/"fixture.svg").write_text("<svg/>")
        (self.root/"audio"/"fixture.ogg").write_bytes(b"fixture")
        (self.root/"js"/"a.js").write_text('const picture = "fixture.svg";')
        (self.root/"js"/"b.js").write_text('const sound = "fixture.ogg";')
        self.index=self.root/"index.html"
        self.index.write_text('<script src="js/a.js"></script><script src="js/b.js"></script>')
        self.profile={"scripts":["js/a.js","js/b.js"],"media_dirs":{"svg":["img"],"ogg":["audio"]},"forbid_disabled_zoom":True}

    def test_actual_node_and_literals(self):
        self.assertEqual(web.check(self.root,self.profile),[])
        (self.root/"audio"/"fixture.ogg").unlink()
        (self.root/"js"/"a.js").write_text('const = ;')
        errors=web.check(self.root,self.profile)
        self.assertEqual(len(errors),2)
        self.assertTrue(any("syntax" in e for e in errors))
        self.assertTrue(any("ogg" in e for e in errors))

    def test_order_and_zoom(self):
        self.index.write_text('user-scalable=no <script src="js/b.js"></script><script src="js/a.js"></script>')
        self.assertEqual(len(web.check(self.root,self.profile)),2)

    def test_path_escape(self):
        self.profile["scripts"]=["../outside.js"]
        with self.assertRaises(ValueError):
            web.check(self.root,self.profile)

    def test_embedded_python_not_executed(self):
        path=self.root/"app.py"
        path.write_text('raise RuntimeError("never executed")\n'
                         'HTML="<script>const item=1;</script>"\nWORKER="const worker=2;"\n')
        self.assertEqual(embedded.extract(path,"HTML","WORKER"),("const item=1;","const worker=2;"))
        p=subprocess.run([sys.executable,str(ROOT/"embedded_js_check.py"),str(path),
                          "--html-variable","HTML","--worker-variable","WORKER"],capture_output=True)
        self.assertEqual(p.returncode,0,p.stderr)
        path.write_text('HTML="<script>const = ;</script>"\nWORKER="const worker=2;"')
        p=subprocess.run([sys.executable,str(ROOT/"embedded_js_check.py"),str(path),
                          "--html-variable","HTML","--worker-variable","WORKER"],capture_output=True)
        self.assertNotEqual(p.returncode,0)

    def test_external_scripts_are_not_inline_closures(self):
        path = self.root / "app.py"
        external = '<script src="/other.js"></script>'
        inline = '<script>let n = 2 < 3 && 1 > 0;</script>'
        for html in (external + inline, inline + external, '<!-- <script> -->' + inline):
            with self.subTest(html=html):
                path.write_text(f"HTML={html!r}\nWORKER='ok'", encoding="utf-8")
                self.assertEqual(embedded.extract(path, "HTML", "WORKER"), ("let n = 2 < 3 && 1 > 0;", "ok"))

    def test_reject_ambiguous_embedded_scripts(self):
        path = self.root / "app.py"
        block = "<script>ok</script>"
        for html in (block * 2, block + "</script>", "<script>let n=1;",
                     block + '<script src="bad"/>', block + '<script src="bad">inline</script>',
                     block + '<script type="module">other</script>', '<script src="only"></script>'):
            with self.subTest(html=html):
                path.write_text(f"HTML={html!r}\nWORKER='ok'", encoding="utf-8")
                with self.assertRaises(ValueError):
                    embedded.extract(path, "HTML", "WORKER")

    def test_missing_literal(self):
        path=self.root/"app.py"
        path.write_text('HTML="<script>const a=1;</script>"\nWORKER=object()')
        with self.assertRaises(ValueError):
            embedded.extract(path,"HTML","WORKER")


if __name__ == "__main__":
    unittest.main()
