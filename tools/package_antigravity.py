"""Build and strictly validate a reproducible GoodMem plugin with Python 3 and agy."""

import argparse
import hashlib
import json
from pathlib import Path
import posixpath
import re
import subprocess
from tempfile import TemporaryDirectory
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "README.md",
    "assets/logo.svg",
    "plugin.json",
    "skills/goodmem-cloud/SKILL.md",
    "skills/goodmem-cloud/references/compare-pipelines.md",
    "skills/goodmem-cloud/references/fine-tune.md",
    "skills/goodmem-instance/SKILL.md",
    "skills/goodmem-instance/references/load-and-query.md",
    "skills/goodmem-instance/scripts/prepare_tickets.py",
)


def validate(path):
    result = subprocess.run(
        ["agy", "plugin", "validate", str(path), "--strict", "--json"],
        capture_output=True, text=True,
    )
    print(result.stdout, end="")
    if result.returncode:
        raise SystemExit(result.stderr or "Antigravity validation failed")
    report = json.loads(result.stdout)
    components = report["components"].copy()
    if (report["name"] != "goodmem" or report["findings"]
            or components.pop("skills", 0) != 2 or any(components.values())):
        raise SystemExit("Expected exactly two skills, no other components and zero findings")


def payload():
    files = {}
    for name in FILES:
        path = ROOT / name
        if path.resolve() != path or not path.is_file():
            raise SystemExit(f"Missing or linked release file: {name}")
        files[name] = path.read_bytes()
        if name.endswith(".md"):
            for target in re.findall(r"\]\(([^)]+)\)", files[name].decode()):
                if target.startswith(("https://", "#")):
                    continue
                relative = posixpath.join(posixpath.dirname(name), target.split("#")[0])
                if posixpath.normpath(relative) not in FILES:
                    raise SystemExit(f"Unpackaged link in {name}: {target}")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="directory outside this checkout")
    output = parser.parse_args().output.resolve()
    if ROOT == output or ROOT in output.parents:
        parser.error("Choose a directory outside the plugin source")
    files = payload()
    manifest = json.loads(files["plugin.json"])
    version = manifest["version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", version) or manifest["logo"] not in files:
        raise SystemExit("Invalid release version or missing logo")
    validate(ROOT)
    output.mkdir(parents=True, exist_ok=True)
    destination = output / f"goodmem-antigravity-v{version}.zip"
    with TemporaryDirectory(dir=output) as temp:
        candidate = Path(temp) / destination.name
        with zipfile.ZipFile(candidate, "w") as archive:
            for name, data in files.items():
                entry = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED)
                print(name)
        validate(candidate)
        candidate.replace(destination)
    print(hashlib.sha256(destination.read_bytes()).hexdigest(), destination)


if __name__ == "__main__":
    main()
