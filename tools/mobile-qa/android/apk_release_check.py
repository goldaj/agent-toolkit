"""Read-only checks of trusted local APK build artifacts.

Extracted metadata/verification checks from AR Pet and asset hash checks from Jade.
No signing, installation, device access, upload or executable code from the APK.
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import zipfile


def require(ok, message):
    if not ok:
        raise ValueError(message)


def command(folder, tool, *args):
    suffix = (".bat" if tool == "apksigner" else ".exe") if os.name == "nt" else ""
    result = subprocess.run([str(folder / (tool + suffix)), *map(str, args)],
                            capture_output=True, timeout=100)
    require(result.returncode == 0, "Android build-tool verification failed: " + tool)
    return result.stdout.decode("utf8", errors="replace")


def parse_metadata(signing, info, package):
    signers = re.findall(r"^Signer #\d+ certificate SHA-256 digest: ([0-9a-fA-F]{64})", signing, re.M)
    require(len(signers) == 1, "Exactly one verified signer required")
    match = re.search(r"^package: name='([^']+)' versionCode='(\d+)' versionName='([^']+)'", info, re.M)
    require(match and match[1] == package, "Wrong package or invalid version")
    launchers = re.findall(r"^launchable-activity: name='([^']+)'", info, re.M)
    permissions = set(re.findall(r"^uses-permission(?:-sdk-\d+)?: name='([^']+)'", info, re.M))
    return {"signer": signers[0].lower(), "code": int(match[2]), "version": match[3],
            "launchers": launchers, "permissions": permissions,
            "debuggable": "application-debuggable" in info}


def metadata(folder, path, package, runner=command):
    signing = runner(folder, "apksigner", "verify", "--print-certs", path)
    info = runner(folder, "aapt", "dump", "badging", path)
    return parse_metadata(signing, info, package)


def verify_archive(path, profile):
    required = profile.get("required_files", [])
    forbidden = profile.get("forbidden_globs", [])
    hashes = profile.get("sha256", {})
    require(all(isinstance(x, list) and all(isinstance(s, str) and s for s in x)
                for x in (required, forbidden)), "Invalid archive file lists")
    require(isinstance(hashes, dict) and all(isinstance(k, str) and isinstance(v, str)
            and re.fullmatch(r"[a-fA-F0-9]{64}", v) for k, v in hashes.items()),
            "Invalid asset hash profile")
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        names = {x.filename for x in entries}
        require(len(names) == len(entries), "Duplicate ZIP entries")
        require(sum(x.file_size for x in entries) <= 2 * 1024**3, "APK exceeds 2 GiB uncompressed QA limit")
        require(archive.testzip() is None, "Damaged APK ZIP")
        require(set(required) <= names, "Required archive member missing")
        require(not any(fnmatch.fnmatchcase(name, pattern) for name in names for pattern in forbidden),
                "Forbidden archive member present")
        for member, expected in hashes.items():
            require(member in names, "Expected hash member missing")
            with archive.open(member) as resource:
                require(hashlib.file_digest(resource, "sha256").hexdigest() == expected.lower(),
                        "Archive member digest mismatch")
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def check(apk, folder, profile, previous=None, runner=command):
    require(isinstance(profile, dict), "Profile must be an object")
    package, code, version = (profile.get("package"), profile.get("version_code"), profile.get("version_name"))
    require(isinstance(package, str) and package and type(code) is int and code > 0
            and isinstance(version, str) and version, "Explicit package and version required")
    current = metadata(folder, apk, package, runner)
    require((current["code"], current["version"]) == (code, version), "Wrong APK version")
    runner(folder, "zipalign", "-c", "-P", "16", "4", apk)
    for key in ("launchers", "required_permissions", "forbidden_permissions", "manifest_required"):
        require(key not in profile or (isinstance(profile[key], list) and
                all(isinstance(x, str) and x for x in profile[key])), "Invalid profile list: " + key)
    if "launchers" in profile:
        require(current["launchers"] == profile["launchers"], "Launchers differ")
    require(set(profile.get("required_permissions", [])) <= current["permissions"], "Required permission missing")
    require(not set(profile.get("forbidden_permissions", [])) & current["permissions"], "Forbidden permission present")
    require(type(profile.get("require_non_debuggable", False)) is bool, "Invalid non-debuggable rule")
    if profile.get("require_non_debuggable"):
        require(not current["debuggable"], "Debuggable release refused")
    if profile.get("manifest_required"):
        manifest = runner(folder, "aapt", "dump", "xmltree", apk, "AndroidManifest.xml")
        require(all(fragment in manifest for fragment in profile["manifest_required"]), "Manifest fragment missing")
    digest = verify_archive(apk, profile)
    if previous:
        older = metadata(folder, previous, package, runner)
        require(current["signer"] == older["signer"] and older["code"] < code,
                "Update signer changed or versionCode not increasing")
    return {"passed": True, "package": package, "version_code": code, "version_name": version,
            "sha256": digest, "bytes": apk.stat().st_size, "update_checked": bool(previous)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    parser.add_argument("--tools", type=Path, required=True, help="Local trusted Android SDK build-tools folder")
    parser.add_argument("--profile", type=Path, required=True)
    parser.add_argument("--previous", type=Path, help="Previous trusted local APK for update verification")
    args = parser.parse_args()
    try:
        # Never pass relative file arguments to the build tools.
        require(args.apk.is_file() and args.apk.suffix.lower() == ".apk", "Expected an APK file")
        if args.previous:
            require(args.previous.is_file() and args.previous.suffix.lower() == ".apk", "Expected previous APK file")
        report = check(args.apk.resolve(), args.tools.resolve(),
                       json.loads(args.profile.read_text(encoding="utf-8")),
                       args.previous.resolve() if args.previous else None)
        print(json.dumps(report, ensure_ascii=False))
    except (OSError, ValueError, zipfile.BadZipFile, subprocess.SubprocessError) as error:
        parser.exit(1, "APK QA failed: " + str(error) + "\n")


if __name__ == "__main__":
    main()
