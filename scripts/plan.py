#!/usr/bin/env python3
"""Plan a build: the ppe-nss release to build from, the ImageBuilder package list and the version tag.

Reads SITE and PROFILE from the environment (PPE_TAG picks a release instead of the newest)
and config/image.json; prints GitHub step outputs (key=value lines).
The build group (ImageBuilder) is the one the release lists the profile under, as ppe-nss renames
and merges groups between releases (ipq807x-1g became ipq807x).
The package list follows the ppe-nss builder (scripts/custom-request.py there): the image's own
packages, the added ones from the snapshot feeds (@snapshot), and the profile defaults the image
leaves out removed, since the release never built them. A config name starting with - removes
that package (e.g. -htop).

An added LuCI app comes from today's snapshot and calls today's LuCI, so LuCI's own base, libraries,
modules and theme then come from the snapshot too: the release's older ones lack functions it uses.
"""
import hashlib
import json
import os
import re
import urllib.request

PKG = re.compile(r"^-?[a-z0-9][a-z0-9+._-]{0,63}$")
LUCI_CORE = re.compile(r"^luci-(base$|lib-|mod-|theme-)")


def fetch(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)


def main():
    site, profile = os.environ["SITE"], os.environ["PROFILE"]
    rels = fetch(f"{site}/releases.json")
    if rels.get("moved"):
        site = rels["moved"]
        rels = fetch(f"{site}/releases.json")
    ppe_tag = os.environ.get("PPE_TAG") or rels["latest"]

    entry = next((b for b in fetch(f"{site}/{ppe_tag}/boards.json") if b["profile"] == profile), None)
    if entry is None:
        raise SystemExit(f"{ppe_tag} has no board with profile {profile}")
    group = entry["group"]
    prof = fetch(f"{site}/{ppe_tag}/{group}/profiles.json")

    raw = open("config/image.json", "rb").read()
    config = json.loads(raw)
    for p in config["packages"]:
        if not PKG.match(p):
            raise SystemExit(f"not a package name: {p!r}")
    add = [p for p in config["packages"] if not p.startswith("-")]
    remove = [p[1:] for p in config["packages"] if p.startswith("-")]

    base = [p for p in entry["packages"] if p not in ("kernel", "libc") and p not in remove]
    defaults = prof["default_packages"] + prof["profiles"][profile].get("device_packages", [])
    # a default the image leaves out is dropped, unless the config adds it back (dropbear, for example)
    dropped = [p for p in defaults if not p.startswith("-") and p not in entry["packages"] and p not in add]
    added = [p for p in add if p not in base]
    if any(p.startswith("luci-app-") for p in added):
        luci = [p for p in base if LUCI_CORE.match(p)]
        base = [p for p in base if p not in luci]
        added = luci + added
    packages = base + [f"{p}@snapshot" for p in added] + [f"-{p}" for p in dropped + remove]

    # ppe-nss-20261214T151905Z-49320005212 -> 20261214T1519
    stamp = re.search(r"(\d{8}T\d{4})", ppe_tag)
    # this script decides the package list too, so a change here is a new version
    with open(__file__, "rb") as f:
        cfg = hashlib.sha256(raw + f.read()).hexdigest()[:7]
    print(f"ppe_tag={ppe_tag}")
    print(f"group={group}")
    print(f"tag=nss-{stamp.group(1) if stamp else ppe_tag}-{cfg}")
    print(f"added={' '.join(added)}")
    print(f"packages={' '.join(packages)}")


if __name__ == "__main__":
    main()
