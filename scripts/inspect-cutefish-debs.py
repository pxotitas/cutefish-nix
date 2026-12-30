#!/usr/bin/env python3
"""Inspect official Cutefish .deb files without compiling or installing them."""

from __future__ import annotations

import hashlib
import json
import pathlib
import subprocess
import tarfile
import urllib.request
import gzip
import email
import email.policy

BASE = "https://download.cutefish.org/debian"
SUITE = "trixie-nightly"
COMPONENT = "main"
ARCH = "amd64"
PACKAGES_URL = f"{BASE}/dists/{SUITE}/{COMPONENT}/binary-{ARCH}/Packages.gz"
TARGETS = ("cutefish-toolkit", "cutefish-framework", "cutefish-compositor")
OUT = pathlib.Path("deb-report")
ROOT = OUT / "root"


def download(url: str, destination: pathlib.Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": "cutefish-nix-deb-port/1.0"})
    with urllib.request.urlopen(request, timeout=60) as response, destination.open("wb") as stream:
        while chunk := response.read(1024 * 1024):
            stream.write(chunk)


def parse_packages(data: bytes) -> dict[str, dict[str, str]]:
    records: dict[str, dict[str, str]] = {}
    for block in data.decode().strip().split("\n\n"):
        message = email.message_from_string(block, policy=email.policy.default)
        package = message.get("Package")
        if package:
            records[package] = {key: str(message.get(key, "")) for key in (
                "Package", "Version", "Architecture", "Filename", "Size",
                "SHA256", "Depends", "Pre-Depends", "Description",
            )}
    return records


def run(*args: str) -> str:
    return subprocess.check_output(args, text=True, stderr=subprocess.STDOUT).strip()


def inspect_elf(root: pathlib.Path) -> list[dict[str, str]]:
    result = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        try:
            header = run("file", "-b", str(path))
        except subprocess.CalledProcessError:
            continue
        if "ELF" not in header:
            continue
        try:
            needed = run("readelf", "-d", str(path))
        except subprocess.CalledProcessError:
            needed = ""
        libraries = []
        for line in needed.splitlines():
            if "(NEEDED)" in line:
                libraries.append(line.split("[", 1)[1].split("]", 1)[0])
        result.append({
            "path": "/" + str(path.relative_to(root)),
            "file": header,
            "needed": libraries,
        })
    return result


def main() -> None:
    OUT.mkdir(exist_ok=True)
    index_path = OUT / "Packages.gz"
    download(PACKAGES_URL, index_path)
    with gzip.open(index_path, "rb") as stream:
        packages = parse_packages(stream.read())

    report = {
        "repository": BASE,
        "suite": SUITE,
        "architecture": ARCH,
        "packages": [],
    }

    for name in TARGETS:
        metadata = packages.get(name)
        if metadata is None:
            raise SystemExit(f"Package {name!r} is absent from {PACKAGES_URL}")

        deb = OUT / f"{name}.deb"
        download(f"{BASE}/{metadata['Filename']}", deb)
        actual = hashlib.sha256(deb.read_bytes()).hexdigest()
        if actual != metadata["SHA256"]:
            raise SystemExit(f"SHA256 mismatch for {name}: expected {metadata['SHA256']}, got {actual}")

        extract = ROOT / name
        extract.mkdir(parents=True, exist_ok=True)
        subprocess.run(["dpkg-deb", "-x", str(deb), str(extract)], check=True)
        control = {
            key: run("dpkg-deb", "-f", str(deb), key)
            for key in ("Package", "Version", "Architecture", "Depends", "Pre-Depends")
        }
        package_report = {
            **control,
            "filename": metadata["Filename"],
            "sha256": actual,
            "size": int(metadata["Size"]),
            "elf": inspect_elf(extract),
            "files": sorted("/" + str(path.relative_to(extract)) for path in extract.rglob("*") if path.is_file() or path.is_symlink()),
        }
        report["packages"].append(package_report)
        print(f"## {name} {control['Version']}")
        print(f"sha256: {actual}")
        print(f"depends: {control['Depends']}")
        print(f"pre-depends: {control['Pre-Depends']}")
        print(f"ELF files: {len(package_report['elf'])}")
        for binary in package_report["elf"]:
            print(f"  {binary['path']}")
            for library in binary["needed"]:
                print(f"    NEEDED {library}")

    (OUT / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"Report written to {OUT / 'report.json'}")


if __name__ == "__main__":
    main()
