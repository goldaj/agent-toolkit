"""Conservative, local-only publication checks. Never prints matched secret values."""
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
RULES = {
    "GitHub token": r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{30,})\b",
    "API key": r"\bsk-(?:(?:proj|svcacct|admin|ant)-)?[A-Za-z0-9_-]{20,}\b",
    "AWS access key": r"\b(?:AKIA|ASIA|ABIA|ACCA)[A-Z0-9]{16}\b",
    "Google API key": r"\bAIza[0-9A-Za-z_-]{35}\b",
    "Slack token": r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b",
    "Stripe key": r"\b(?:sk|rk)_(?:live|test)_[a-zA-Z0-9]{12,}\b",
    "Package / model token": r"\b(?:npm|hf)_[A-Za-z0-9]{20,}\b",
    "Private key": r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----",
    "JWT": r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b",
    "Telegram token": r"\b\d{7,14}:[A-Za-z0-9_-]{30,45}\b",
    "Credential URL": r"\b(?:https?|ssh|ftp|sftp|postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis|amqp)://[^/\s:@]+:[^/\s@]+@[^/\s]+",
    "Webhook credential": r"https://(?:hooks\.slack\.com/services/|discord(?:app)?\.com/api/webhooks/)[^\s\"'<>]+",
}
PATTERNS = [(name, re.compile(pattern)) for name, pattern in RULES.items()]
SENSITIVE_EXTENSIONS = {".pem", ".key", ".p12", ".pfx", ".jks", ".keystore"}
SENSITIVE_NAMES = {"id_rsa", "id_ed25519", "credentials.json", "secrets.json"}


def blocked_path(path):
    name = PurePosixPath(path).name.lower()
    return (
        name in SENSITIVE_NAMES
        or name == ".env"
        or (name.startswith(".env.") and name != ".env.example")
        or PurePosixPath(name).suffix in SENSITIVE_EXTENSIONS
    )


def inspect_text(text):
    """Report only rule name and line number; never the match or containing line."""
    result = []
    for name, pattern in PATTERNS:
        for match in pattern.finditer(text):
            result.append((name, text.count("\n", 0, match.start()) + 1))
    return result


def tracked():
    raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    return [entry.decode("utf-8") for entry in raw.split(b"\0") if entry]


def main():
    issues = 0
    files = tracked()
    for entry in files:
        if blocked_path(entry):
            print("Blocked sensitive filename (not displayed).", file=sys.stderr)
            issues += 1
            continue
        path = ROOT / entry
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(ROOT):
            print("Blocked unreadable, linked or external tracked file.", file=sys.stderr)
            issues += 1
            continue
        try:
            text = path.read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            print("Blocked non-text tracked file: review required.", file=sys.stderr)
            issues += 1
            continue
        for rule, line in inspect_text(text):
            print(f"{rule} detected in tracked file (line {line}; value withheld).", file=sys.stderr)
            issues += 1
    if issues:
        print(f"Publication check failed: {issues} issue(s); inspect locally.", file=sys.stderr)
        return 1
    print(f"Publication check: {len(files)} tracked files, no matching credential signatures.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
