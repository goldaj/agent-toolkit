"""Compare inspected AR Pet metadata function, with simulated tool output only."""
import ast
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from apk_release_check import parse_metadata, require


def main():
    source = Path(sys.argv[1])
    tree = ast.parse(source.read_text(encoding="utf-8"))
    fn = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "metadata")
    isolated = ast.Module(body=[fn], type_ignores=[])
    ast.fix_missing_locations(isolated)
    package = "fr.arpet.app"
    count = 0
    for code, version, digest in [(1,"1.0","a"*64),(23,"2.3","b"*64),(99,"4.0","c"*64)]:
        signing = "Signer #1 certificate SHA-256 digest: " + digest
        info = f"package: name='{package}' versionCode='{code}' versionName='{version}'\n"
        namespace={"re":re,"verify":require,
                   "command":lambda folder,tool,*args: signing if tool=="apksigner" else info}
        exec(compile(isolated, "<inspected metadata>", "exec"),namespace)
        old = namespace["metadata"](None,None)
        current = parse_metadata(signing,info,package)
        assert old[:3] == (current["signer"],current["code"],current["version"])
        count += 1
    print(f"AR Pet metadata parity: {count} synthetic cases")


if __name__ == "__main__":
    main()
