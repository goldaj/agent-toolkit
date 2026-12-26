"""Extract literal embedded PWA scripts from Python AST and syntax-check with Node.

The source Python and JavaScript are never run.
"""
import argparse
import ast
import subprocess
import tempfile
from html.parser import HTMLParser
from pathlib import Path


class _Scripts(HTMLParser):
    """Select one literal inline script, ignoring closed external references."""

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.inline = None
        self.external = False
        self.parts = None

    def handle_starttag(self, tag, attrs):
        if tag != "script":
            return
        sources = [value for name, value in attrs if name == "src"]
        self.external = len(sources) == 1 and bool((sources[0] or "").strip())
        if not self.external and (self.get_starttag_text() != "<script>" or self.inline is not None):
            raise ValueError("Expected one plain inline script")
        self.parts = []

    def handle_startendtag(self, tag, attrs):
        if tag == "script":
            raise ValueError("Script must have a closing tag")

    def handle_data(self, data):
        if self.parts is not None:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag != "script":
            return
        if self.parts is None:
            raise ValueError("Unexpected script end")
        code = "".join(self.parts)
        if self.external:
            if code.strip():
                raise ValueError("Mixed external and inline code")
        else:
            self.inline = code
        self.parts = None

    def javascript(self, html):
        self.feed(html)
        self.close()
        if self.parts is not None or self.inline is None:
            raise ValueError("Expected one closed inline script")
        return self.inline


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
    if not isinstance(index, str) or not isinstance(worker, str):
        raise ValueError("Expected literal HTML and worker")
    return _Scripts().javascript(index), worker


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
