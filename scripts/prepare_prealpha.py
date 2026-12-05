#!/usr/bin/env python3
"""Prepare the pinned Bannerlator source as the Winlator Mali 1.0.0 Pre-Alpha app."""
from __future__ import annotations

import shutil
from pathlib import Path


def replace_once(content: str, old: str, new: str, label: str) -> str:
    count = content.count(old)
    if count != 1:
        raise SystemExit(f"expected exactly one {label!r}, found {count}")
    return content.replace(old, new, 1)


def main() -> None:
    source_root = Path(__file__).resolve().parents[1]
    app_root = Path.cwd()

    gradle_file = app_root / "app" / "build.gradle"
    strings_file = app_root / "app" / "src" / "main" / "res" / "values" / "strings.xml"
    if not gradle_file.is_file() or not strings_file.is_file():
        raise SystemExit("run this script from the Bannerlator repository root (the app submodule)")

    gradle = gradle_file.read_text(encoding="utf-8")
    gradle = replace_once(gradle, "versionCode 111", "versionCode 1000", "versionCode")
    gradle = replace_once(gradle, 'versionName "3.3.1"', 'versionName "1.0.0 Pre-Alpha"', "versionName")
    gradle = replace_once(gradle, 'applicationId "com.winlator.banner"', 'applicationId "com.winlator.mali"', "standard applicationId")
    gradle = replace_once(
        gradle,
        'resValue "string", "app_name", "Bannerlator Bionic"',
        'resValue "string", "app_name", "Winlator Mali"',
        "standard app label",
    )
    gradle_file.write_text(gradle, encoding="utf-8")

    strings = strings_file.read_text(encoding="utf-8")
    strings = replace_once(
        strings,
        "<string name=\"app_name\">Bannerlator Bionic</string>",
        "<string name=\"app_name\">Winlator Mali</string>",
        "main app label",
    )
    strings_file.write_text(strings, encoding="utf-8")

    icon_root = source_root / "branding" / "winlator-icon" / "app" / "src" / "main" / "res"
    resource_root = app_root / "app" / "src" / "main" / "res"
    if not icon_root.is_dir():
        raise SystemExit(f"original Winlator icon source is missing: {icon_root}")

    copied = 0
    for src in icon_root.rglob("*"):
        if not src.is_file():
            continue
        relative = src.relative_to(icon_root)
        dst = resource_root / relative
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        copied += 1

    expected_icon = resource_root / "mipmap-xxxhdpi" / "ic_launcher.png"
    if copied != 18 or not expected_icon.is_file():
        raise SystemExit(f"launcher icon copy incomplete: copied {copied} files")

    print("Prepared Winlator Mali 1.0.0 Pre-Alpha")
    print("  applicationId: com.winlator.mali")
    print("  versionCode: 1000")
    print("  versionName: 1.0.0 Pre-Alpha")
    print(f"  original Winlator launcher resources copied: {copied}")


if __name__ == "__main__":
    main()
