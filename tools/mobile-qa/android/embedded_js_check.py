"""Extract literal embedded PWA scripts from Python AST and syntax-check with Node.

The source Python and JavaScript are never run.
"""
import argparse
import ast
import subprocess
import tempfile
from pathlib import Path


def extract(source: Path, html_var: str, worker_var: str):
    tree = ast.parse(source.read_text(encoding="utf-8"))
    index = worker = None
    for node in tree.body:
        if not isinstance(node, ast.Assign) or not isinstance(node.value, ast.Constant):
            continue
        for target in node.targets:
            if isinstance(target, ast.Name):
                if target.id == html_var:
                    index = node.value.value
                if target.id == worker_var:
                    worker = node.value.value
    if not isinstance(index, str) or not isinstance(worker, str) or index.count("<script>") != 1 or index.count("</script>") != 1:
        raise ValueError("Expected literal HTML with one plain inline script and literal worker")
    return index.split("<script>", 1)[1].split("</script>", 1)[0], worker


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("--html-variable", default="INDEX")
    p.add_argument("--worker-variable", default="SERVICE_WORKER")
    args = p.parse_args()
    try:
        inline, worker = extract(args.source, args.html_variable, args.worker_variable)
        with tempfile.TemporaryDirectory() as folder:
            for name, code in (("inline.js", inline), ("worker.js", worker)):
                path = Path(folder) / name
                path.write_text(code, encoding="utf-8")
                subprocess.run(["node", "--check", str(path)], check=True, capture_output=True, timeout=30)
        print("PASS: mobile inline script and service worker parse as JavaScript")
    except (ValueError, SyntaxError, OSError, subprocess.SubprocessError) as exc:
        p.exit(1, "Embedded JS check failed: " + str(exc) + "\n")


if __name__ == "__main__":
    main()
