#!/usr/bin/env python3
"""Assemble a release into one versioned directory.

Run after `npm run package`, which is what produces the .ablx.

    release/Audiosina-Empty-Duplicate-Track-1.0.0/
      Audiosina-Empty-Duplicate-Track-1.0.0.ablx
      INSTALL.md

The .ablx name is not ours to choose: the CLI builds it from the manifest name
with whitespace hyphenated, so this script derives it the same way rather than
globbing for whatever happens to be lying around.
"""
import json
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
RELEASE = ROOT / "release"

INSTALL = """# {name} {version}

Adds **Duplicate Track Without Clips** to the track header context menu.

Live's own Duplicate brings the clips along. This one copies the track --
devices, mixer settings, routing, name -- and then strips every clip from the
copy: session slots, arrangement clips and take lanes. Duplicating a group
track empties its children too.

## Install

Double-click `{ablx}`, or drag it onto Live.

Needs Live 12 with the Extensions API 1.0.0 or later.

## Using it

Right-click an audio or MIDI track header and choose **Duplicate Track Without
Clips**. Extension items are appended after Live's own, so look at the bottom
of the menu.

The duplicate lands where Live's own Duplicate would put it, and the whole
thing is one undo away.
"""


def main():
    manifest = json.loads((ROOT / "manifest.json").read_text())
    package = json.loads((ROOT / "package.json").read_text())
    name, version = manifest["name"], manifest["version"]

    # A .ablx built from a manifest that disagrees with package.json is a
    # release nobody can trace back to a commit.
    if package["version"] != version:
        sys.exit(
            f"version mismatch: manifest.json {version}, "
            f"package.json {package['version']}"
        )

    slug = re.sub(r"\s+", "-", name)
    ablx = ROOT / f"{slug}-{version}.ablx"
    if not ablx.exists():
        sys.exit(f"{ablx.name} not found. Run: npm run package")

    target = RELEASE / f"{slug}-{version}"
    # Rebuilt from scratch, so a stale file from an earlier attempt cannot ride
    # along into a release.
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)

    shutil.move(str(ablx), target / ablx.name)
    (target / "INSTALL.md").write_text(
        INSTALL.format(name=name, version=version, ablx=ablx.name)
    )

    print(f"release/{target.name}/")
    for path in sorted(target.rglob("*")):
        if path.is_file():
            rel = path.relative_to(target)
            print(f"  {str(rel):<45} {path.stat().st_size:>7} bytes")


if __name__ == "__main__":
    main()
