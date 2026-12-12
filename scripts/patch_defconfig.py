#!/usr/bin/env python3
"""
Merge Droidspaces required configs into platina_defconfig without duplicates.
- For every CONFIG_X=value line in droidspaces.config, remove any existing
  'CONFIG_X=...' or '# CONFIG_X is not set' line, then append the desired one.
- For '# CONFIG_X is not set' entries, ensure the option is disabled.
"""
import sys
import re
from pathlib import Path


def merge(base_path: Path, fragment_path: Path, out_path: Path) -> None:
    lines = base_path.read_text(encoding="utf-8", errors="replace").splitlines()
    frag = [l.strip() for l in fragment_path.read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.strip().startswith("# Droidspaces")
            and not l.strip().startswith("# Source:")]

    # Parse desired options: name -> full line
    desired = {}
    for line in frag:
        m = re.match(r"^#\s*(CONFIG_[A-Z0-9_]+)\s+is not set$", line)
        if m:
            desired[m.group(1)] = line
            continue
        m = re.match(r"^(CONFIG_[A-Z0-9_]+)=", line)
        if m:
            desired[m.group(1)] = line

    out = []
    seen = set()
    for line in lines:
        m = re.match(r"^(?:#\s*)?(CONFIG_[A-Z0-9_]+)(?:=|\s+is not set)", line.strip())
        if m and m.group(1) in desired:
            name = m.group(1)
            if name not in seen:
                out.append(desired[name])
                seen.add(name)
            # else: drop duplicate
        else:
            out.append(line)

    # Append any desired options not present in base
    for name, line in desired.items():
        if name not in seen:
            out.append(line)

    out_path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"[patch_defconfig] wrote {out_path} ({len(desired)} options enforced)")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("usage: patch_defconfig.py BASE DEFCONFIG_OUT FRAGMENT")
        sys.exit(2)
    merge(Path(sys.argv[1]), Path(sys.argv[3]), Path(sys.argv[2]))
