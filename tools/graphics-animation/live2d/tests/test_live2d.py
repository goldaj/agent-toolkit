"""Synthetic fixtures only. No real model, image or installed SDK."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from motion import export_file, export_motion, read_json
from package_audit import audit_package


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


def motion_source():
    return read_json(HERE / "examples/editable-motion.json")[0]


def fixture(root, names=None, parameters=None, groups=None):
    names = names or ("demo.model3.json","demo.moc3","demo.physics3.json","demo.cdi3.json")
    parameters = parameters or ["ParamDemoBlink","ParamDemo"]
    groups = groups or {"EyeBlink":["ParamDemoBlink"]}
    for file in (names[1],"textures/demo.png"):
        path = root / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"synthetic placeholder; not a valid native asset")
    write_json(root / names[2], {"Version":3})
    write_json(root / names[3], {"Parameters":[{"Id":p} for p in parameters]})
    write_json(root / "expressions/neutral.exp3.json",{"Type":"Live2D Expression"})
    model = {"Version":3,"FileReferences":{
        "Moc":names[1],"Textures":["textures/demo.png"],"Physics":names[2],"DisplayInfo":names[3],
        "Expressions":[{"Name":"neutral","File":"expressions/neutral.exp3.json"}]},
        "Groups":[{"Target":"Parameter","Name":k,"Ids":v} for k,v in groups.items()]}
    write_json(root / names[0],model)
    return root / names[0], model


class MotionTests(unittest.TestCase):
    def test_exact_metadata_and_control_values(self):
        document = export_motion(motion_source())
        self.assertEqual(document["Version"],3)
        self.assertEqual(document["Meta"]["TotalSegmentCount"],2)
        self.assertEqual(document["Meta"]["TotalPointCount"],5)
        self.assertEqual(document["Curves"][0]["Segments"],
                         [0.,0.,1,.333333,.2,.666667,.4,1.,.5,0,2.,0.])

    def test_linear_and_multiple_tracks(self):
        source=motion_source()
        second=copy.deepcopy(source["curves"][0])
        second["parameter"]="ParamOther"
        second["keys"][0]["interpolation"]="LINEAR"
        source["curves"].append(second)
        document=export_motion(source)
        self.assertEqual(document["Meta"]["CurveCount"],2)
        self.assertEqual(document["Meta"]["TotalPointCount"],8)

    def test_source_errors(self):
        for label, change in (
                ("duplicate",lambda s:s["curves"].append(copy.deepcopy(s["curves"][0]))),
                ("bad time",lambda s:s["curves"][0]["keys"][1].update(time=0)),
                ("bad handle",lambda s:s["curves"][0]["keys"][0].update(out=[.2,.1])),
                ("bad interpolation",lambda s:s["curves"][0]["keys"][0].update(interpolation="OTHER")),
                ("bool",lambda s:s.update(fps=True)),
                ("NaN",lambda s:s.update(duration=float("nan"))),
                ("zero",lambda s:s.update(duration=0))):
            source=motion_source()
            change(source)
            with self.subTest(label=label),self.assertRaises(ValueError):
                export_motion(source)

    def test_batch_check_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            source=root/"source.json"
            write_json(source,[motion_source()])
            output=root/"out"
            self.assertEqual(export_file(source,output),[output/"neutral-demo.motion3.json"])
            self.assertEqual(export_file(source,output,check=True),[output/"neutral-demo.motion3.json"])
            with self.assertRaises(ValueError):
                export_file(source,output)
            altered=read_json(output/"neutral-demo.motion3.json")
            altered["Meta"]["Fps"]=99
            write_json(output/"neutral-demo.motion3.json",altered)
            with self.assertRaises(ValueError):
                export_file(source,output,check=True)
            export_file(source,output,overwrite=True)
            self.assertEqual(export_file(source,output,check=True),[output/"neutral-demo.motion3.json"])

    def test_batch_traversal_duplicates_and_preflight(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for invalid in ("../escape","A/B","A\\B","CON","C:evil"):
                source=motion_source()
                source["id"]=invalid
                write_json(root/"source.json",[source])
                with self.subTest(invalid=invalid),self.assertRaises(ValueError):
                    export_file(root/"source.json",root/"out")
                self.assertFalse((root/"out").exists())
            first=motion_source()
            second=copy.deepcopy(first)
            second["id"]=first["id"].upper()
            write_json(root/"source.json",[first,second])
            with self.assertRaises(ValueError):
                export_file(root/"source.json",root/"out")
            self.assertFalse((root/"out").exists())

    def test_cli_and_invalid_json(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            out=root/"out"
            result=subprocess.run([sys.executable,str(HERE/"motion.py"),
                                   str(HERE/"examples/editable-motion.json"),str(out)],
                                  capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            invalid=root/"bad.json"
            invalid.write_text('[{"id":"a","id":"b"}]',encoding="utf-8")
            result=subprocess.run([sys.executable,str(HERE/"motion.py"),str(invalid),str(out)],
                                  capture_output=True,text=True)
            self.assertEqual(result.returncode,1)
            self.assertEqual(json.loads(result.stdout)["status"],"error")


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.model_file,self.model=fixture(self.root)

    def save(self):
        write_json(self.model_file,self.model)

    def test_positive_and_profile(self):
        report=audit_package(self.model_file,read_json(HERE/"examples/package-profile.json"))
        self.assertEqual(report["status"],"ok",report)
        self.assertEqual([report["textures"],report["expressions"],
                          report["cdi_parameter_ids"]],[1,1,2])
        self.assertEqual(report["checked_files"],6)

    def test_optional_features_are_not_mandatory(self):
        for field in ("Physics","DisplayInfo","Expressions"):
            del self.model["FileReferences"][field]
        self.model.pop("Groups")
        self.save()
        self.assertEqual(audit_package(self.model_file)["status"],"ok")
        self.assertEqual(audit_package(self.model_file,{"require_physics":True})["status"],"error")

    def test_missing_empty_lfs_and_paths(self):
        for value in ("../outside.png","C:/other.png","/outside.png","textures\\demo.png","missing.png"):
            self.model["FileReferences"]["Textures"]=[value]
            self.save()
            with self.subTest(value=value):
                self.assertEqual(audit_package(self.model_file)["status"],"error")
        self.model["FileReferences"]["Textures"]=["textures/demo.png"]
        self.save()
        path=self.root/"textures/demo.png"
        for content in (b"",b"version https://git-lfs.github.com/spec/v1\noid sha256:000"):
            path.write_bytes(content)
            self.assertEqual(audit_package(self.model_file)["status"],"error")

    def test_symlink_escape(self):
        with tempfile.TemporaryDirectory() as outside:
            target=Path(outside)/"external.png"
            target.write_bytes(b"placeholder")
            link=self.root/"escape.png"
            try:
                link.symlink_to(target)
            except (OSError,NotImplementedError):
                self.skipTest("symlinks unavailable")
            self.model["FileReferences"]["Textures"]=["escape.png"]
            self.save()
            self.assertEqual(audit_package(self.model_file)["status"],"error")

    def test_duplicate_reference_expression_and_parameter(self):
        refs=self.model["FileReferences"]
        refs["Textures"]*=2
        refs["Expressions"]*=2
        self.save()
        write_json(self.root/"demo.cdi3.json",{"Parameters":[{"Id":"x"},{"Id":"x"}]})
        report=audit_package(self.model_file)
        self.assertEqual(report["status"],"error")
        self.assertEqual(len(report["errors"]),3)

    def test_required_groups_and_cdi(self):
        self.model["Groups"]=[]
        self.save()
        report=audit_package(self.model_file,{"required_groups":{"EyeBlink":["ParamFoo"]},
                                              "required_cdi_parameters":["ParamFoo"]})
        self.assertEqual(report["status"],"error")
        self.assertEqual(len(report["errors"]),2)

    def test_malformed_expression(self):
        (self.root/"expressions/neutral.exp3.json").write_text("not JSON",encoding="utf-8")
        self.assertEqual(audit_package(self.model_file)["status"],"error")

    def test_configurable_expected_names_and_fallback_cdi(self):
        del self.model["FileReferences"]["DisplayInfo"]
        self.save()
        profile={"expected_names":{"Moc":"demo.moc3","DisplayInfo":"demo.cdi3.json"},
                 "fallback_display_info":"demo.cdi3.json","required_cdi_parameters":["ParamDemo"]}
        self.assertEqual(audit_package(self.model_file,profile)["status"],"ok")
        profile["expected_names"]["Moc"]="different.moc3"
        self.assertEqual(audit_package(self.model_file,profile)["status"],"error")

    def test_cli_no_native_rendering(self):
        result=subprocess.run([sys.executable,str(HERE/"package_audit.py"),str(self.model_file)],
                              capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(json.loads(result.stdout)["status"],"ok")


if __name__=="__main__":
    unittest.main()
