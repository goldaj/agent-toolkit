"""Optional parity on read-only synthetic inputs; use a trusted pinned source checkout."""
import argparse
import copy
import importlib.util
from pathlib import Path
import sys
import tempfile

from test_live2d import fixture, motion_source, write_json
from motion import export_motion
from package_audit import audit_package


def load(path, module_name):
    spec=importlib.util.spec_from_file_location(module_name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jade-root",type=Path,required=True)
    args=parser.parse_args()
    base=args.jade_root/"jade-modeling/tools"
    old_motion=load(base/"export_r21_intent_motions.py","reference_motion")
    old_package=load(base/"validate_jade_vts_package.py","reference_package")
    motions=[]
    for duration in (.25,1.3,2.0,3.7):
        for loop in (False,True):
            source=motion_source()
            source["duration"]=duration
            source["loop"]=loop
            keys=source["curves"][0]["keys"]
            keys[1]["time"]=duration*.4
            keys[2]["time"]=duration
            motions.append(source)
            linear=copy.deepcopy(source)
            linear["curves"][0]["keys"][0]["interpolation"]="LINEAR"
            motions.append(linear)
    for source in motions:
        assert old_motion.export_motion(source)==export_motion(source), "motion export parity mismatch"

    profile={"require_physics":True,"require_expressions":True,"require_display_info":True,
             "required_groups":{"EyeBlink":["ParamEyeLOpen","ParamEyeROpen"],"LipSync":["ParamMouthOpenY"]},
             "required_cdi_parameters":sorted(old_package.EXPECTED_CDI_PARAMETERS)}
    names=(old_package.MODEL3_NAME,old_package.EXPECTED_MOC,old_package.EXPECTED_PHYSICS,old_package.EXPECTED_CDI)
    profile["expected_names"]={"Moc":names[1],"Physics":names[2],"DisplayInfo":names[3]}
    profile["fallback_display_info"]=names[3]

    def change(root,model,case):
        files=model["FileReferences"]
        if case=="missing texture": (root/"textures/demo.png").unlink()
        elif case=="invalid texture suffix":
            (root/"textures/demo.png").rename(root/"textures/demo.jpg")
            files["Textures"]=["textures/demo.jpg"]
        elif case=="duplicate texture": files["Textures"]*=2
        elif case=="duplicate expression": files["Expressions"]*=2
        elif case=="missing group": model["Groups"]=[]
        elif case=="missing parameter": write_json(root/names[3],{"Parameters":[]})
        elif case=="bad physics": write_json(root/names[2],{"Version":2})
        elif case=="missing moc": (root/names[1]).unlink()

    cases=("positive","missing texture","invalid texture suffix","duplicate texture",
           "duplicate expression","missing group","missing parameter","bad physics","missing moc")
    for case in cases:
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            model_file,model=fixture(root,names,profile["required_cdi_parameters"],profile["required_groups"])
            change(root,model,case)
            write_json(model_file,model)
            old=old_package._validate(root)
            new=audit_package(model_file,profile)
            expected="ok" if case=="positive" else "error"
            assert old["status"]==new["status"]==expected, (case,old,new)
    print(f"Parity: {len(motions)} exact motion exports; {len(cases)} package verdicts matched.")
    print("Synthetic cases only; no native model or rendering validated.")


if __name__=="__main__":
    main()
