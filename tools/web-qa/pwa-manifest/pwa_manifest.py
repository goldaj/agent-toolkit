"""Check declared PWA manifest fields and PNG header dimensions locally."""
import json
from pathlib import Path
import argparse

PNG_SIGNATURE=b"\x89PNG\r\n\x1a\n"


def manifest_contract(manifest,*,theme_color=None,background_color=None,required_icons=()):
    """Assert explicitly required colors and icon declarations; no URL resolution."""
    if not isinstance(manifest,dict): raise ValueError("Manifest must be an object")
    for field,expected in (("theme_color",theme_color),("background_color",background_color)):
        if expected is not None:
            current=manifest.get(field)
            if not isinstance(expected,str) or not isinstance(current,str) or current.lower()!=expected.lower():
                raise ValueError(f"{field} differs from explicit expectation")
    if required_icons:
        icons=manifest.get("icons")
        if not isinstance(icons,list) or any(not isinstance(item,dict) for item in icons):
            raise ValueError("icons must be a list of objects")
        for src,sizes in required_icons:
            if not any(item.get("src")==src and (sizes is None or item.get("sizes")==sizes) for item in icons):
                raise ValueError(f"Expected icon declaration missing: {src!r}, {sizes!r}")


def png_dimensions(path):
    """Read only a PNG's leading IHDR. Not a complete PNG validation or decoding."""
    with Path(path).open("rb") as f: header=f.read(33)
    if len(header)!=33 or header[:8]!=PNG_SIGNATURE or header[8:12]!=b"\x00\x00\x00\r" or header[12:16]!=b"IHDR":
        raise ValueError("Missing complete PNG IHDR header")
    dimensions=tuple(int.from_bytes(header[offset:offset+4],"big") for offset in (16,20))
    if any(n==0 or n>2**31-1 for n in dimensions): raise ValueError("Invalid PNG dimensions")
    return dimensions


def check_png(path,width,height):
    actual=png_dimensions(path)
    if actual!=(width,height):
        raise ValueError(f"PNG dimensions differ: {actual} != {(width,height)}")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest",type=Path)
    parser.add_argument("--theme-color")
    parser.add_argument("--background-color")
    parser.add_argument("--icon",nargs=2,action="append",default=[],metavar=("SRC","SIZES"),
                        help="literal required declaration; use '-' for any sizes field")
    args=parser.parse_args()
    if args.theme_color is None and args.background_color is None and not args.icon:
        parser.error("Provide at least one explicit expectation")
    try:
        data=json.loads(args.manifest.read_text(encoding="utf-8"))
        manifest_contract(data,theme_color=args.theme_color,background_color=args.background_color,
                          required_icons=[(src,None if size=="-" else size) for src,size in args.icon])
    except (ValueError,OSError) as exc:
        parser.error(str(exc))
    print("PASS: PWA manifest matches explicit expectations")


if __name__=="__main__": main()
