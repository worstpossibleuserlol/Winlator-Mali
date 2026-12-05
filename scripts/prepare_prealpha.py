#!/usr/bin/env python3
"""Prepare the pinned upstream app source as Winlator Mali 1.0.0 Pre-Alpha."""
from __future__ import annotations
import shutil
from pathlib import Path


def replace_exactly(content: str, old: str, new: str, expected: int, label: str) -> str:
    count = content.count(old)
    if count != expected:
        raise SystemExit(f"expected {expected} {label!r} occurrence(s), found {count}")
    return content.replace(old, new)


def patch_file(app_root: Path, relative: str, patches: list[tuple[str, str, int, str]]) -> None:
    path = app_root / "app" / "src" / "main" / relative
    if not path.is_file():
        raise SystemExit(f"required UI file is missing: {path}")
    content = path.read_text(encoding="utf-8")
    for before, after, count, label in patches:
        content = replace_exactly(content, before, after, count, f"{relative}: {label}")
    path.write_text(content, encoding="utf-8")


def main() -> None:
    source_root = Path(__file__).resolve().parents[1]
    app_root = Path.cwd()
    gradle_file = app_root / "app" / "build.gradle"
    strings_file = app_root / "app" / "src" / "main" / "res" / "values" / "strings.xml"
    if not gradle_file.is_file() or not strings_file.is_file():
        raise SystemExit("run this script from the checked-out app source root")

    gradle = gradle_file.read_text(encoding="utf-8")
    gradle = replace_exactly(gradle, "versionCode 111", "versionCode 1000", 1, "versionCode")
    gradle = replace_exactly(gradle, 'versionName "3.3.1"', 'versionName "1.0.0 Pre-Alpha"', 1, "versionName")
    gradle = replace_exactly(gradle, 'applicationId "com.winlator.banner"', 'applicationId "com.winlator.mali"', 1, "standard applicationId")
    gradle = replace_exactly(gradle, 'resValue "string", "app_name", "Bannerlator Bionic"', 'resValue "string", "app_name", "Winlator Mali"', 1, "standard app label")
    gradle_file.write_text(gradle, encoding="utf-8")

    strings = strings_file.read_text(encoding="utf-8")
    strings = replace_exactly(strings, '<string name="app_name">Bannerlator Bionic</string>', '<string name="app_name">Winlator Mali</string>', 1, "main app label")
    strings = replace_exactly(
        strings,
        "Makes the GPU report itself to the game as a Steam Deck, which can unlock better graphics settings or code paths in some games. Only works on Bannerlator\\'s own (Banners-Turnip) drivers — ignored on stock Turnip.",
        "Makes the GPU report itself to the game as a Steam Deck, which can unlock better graphics settings or code paths in some games. It applies only to the supported Banners-Turnip driver stack; it does not enable a Mali driver feature.",
        1,
        "Adreno-only Steam Deck emulation explanation",
    )
    strings = replace_exactly(strings, "https://github.com/The412Banner/Bannerlator/releases", "https://github.com/worstpossibleuserlol/Winlator-Mali/releases", 1, "in-app release link")
    if "Bannerlator" not in strings:
        raise SystemExit("expected upstream app branding in strings.xml")
    strings_file.write_text(strings.replace("Bannerlator", "Winlator Mali"), encoding="utf-8")

    resource_root = app_root / "app" / "src" / "main" / "res"
    lab_files = sorted(resource_root.glob("values*/strings_lab.xml"))
    if not lab_files:
        raise SystemExit("no localized strings_lab.xml resources were found")
    translated_files = translated_terms = 0
    for lab_file in lab_files:
        content = lab_file.read_text(encoding="utf-8")
        count = content.count("Bannerlator")
        if count:
            translated_files += 1
            translated_terms += count
            lab_file.write_text(content.replace("Bannerlator", "Winlator Mali"), encoding="utf-8")
    if translated_files == 0 or translated_terms < 5:
        raise SystemExit("localized app branding was not found; refusing a partial rebrand")

    patch_file(app_root, "java/com/winlator/star/ui/deck/DeckOnboarding.kt", [
        ('"Welcome to Bannerlator"', '"Welcome to Winlator Mali"', 1, "welcome heading"),
        ('"Set up Bannerlator"', '"Set up Winlator Mali"', 2, "setup headings"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/NeonArt.kt", [("Bannerlator", "Winlator Mali", 2, "logo wordmark")])
    patch_file(app_root, "java/com/winlator/star/ui/simple/LabFrame.kt", [('"Bannerlator"', '"Winlator Mali"', 2, "Lab header labels")])
    patch_file(app_root, "java/com/winlator/star/ui/simple/LabSettingsDialogs.kt", [
        ('Text("Bannerlator Bionic"', 'Text("Winlator Mali"', 1, "About title"),
        ('"The412Banner" to "Bannerlator",', '"The412Banner" to "The412Banner",', 1, "upstream contributor label"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/deck/settings/DeckAppSettings.kt", [('overline = "Bannerlator"', 'overline = "Winlator Mali"', 1, "Deck settings overline")])
    patch_file(app_root, "java/com/winlator/star/ui/deck/DeckShell.kt", [('?: "Bannerlator"', '?: "Winlator Mali"', 1, "Deck fallback title")])
    patch_file(app_root, "java/com/winlator/star/ui/simple/LabLaunchDialogs.kt", [("Bannerlator", "Winlator Mali", 2, "launch dialog copy")])

    glossary_path = app_root / "app" / "src" / "main" / "java" / "com" / "winlator" / "star" / "ui" / "components" / "GlossarySheet.kt"
    glossary = glossary_path.read_text(encoding="utf-8")
    glossary = replace_exactly(glossary,
        "The open-source Vulkan driver for Adreno GPUs that Bannerlator uses for best performance and compatibility.",
        "Turnip is an open-source Vulkan driver for Adreno GPUs. It is not a Mali driver; Winlator Mali keeps the OEM Mali driver as its default.",
        1, "Turnip glossary entry")
    glossary = replace_exactly(glossary,
        "A loader that lets Bannerlator use a custom GPU driver (like Turnip) instead of your phone's built-in one — usually for better speed and compatibility on Adreno.",
        "A loader for supported custom Android GPU drivers such as Turnip on Adreno devices. It does not make Turnip compatible with Mali GPUs.",
        1, "Adrenotools glossary entry")
    glossary = replace_exactly(glossary,
        "Makes the GPU report itself to the game as a Steam Deck, which can unlock better graphics settings or code paths in some games. Only works on Bannerlator's own (Banners-Turnip) drivers — ignored on stock Turnip.",
        "Makes the GPU report itself to the game as a Steam Deck, which can unlock better graphics settings or code paths in some games. It applies only to the supported Banners-Turnip driver stack; it does not enable a Mali driver feature.",
        1, "Steam Deck emulation glossary entry")
    glossary = replace_exactly(glossary, "Bannerlator", "Winlator Mali", 6, "remaining glossary brand labels")
    glossary_path.write_text(glossary, encoding="utf-8")

    patch_file(app_root, "java/com/winlator/star/ui/screens/PerfDisclaimerDialog.kt", [("Bannerlator", "Winlator Mali", 2, "performance disclaimer")])
    patch_file(app_root, "java/com/winlator/star/ui/simple/LabLogs.kt", [("Bannerlator", "Winlator Mali", 5, "Lab log descriptions")])
    patch_file(app_root, "java/com/winlator/star/ui/files/FmOps.kt", [
        ('Triple("Bannerlator", HomeIcons.folder, File(internal, "Bannerlator")),',
         'Triple("Winlator Mali", HomeIcons.folder, File(internal, "Bannerlator")),',
         1, "file-manager display label"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/screens/WineChannelInfo.kt", [("Bannerlator", "Winlator Mali", 3, "Wine channel explanations")])
    patch_file(app_root, "java/com/winlator/star/ui/XServerDrawer.kt", [("Bannerlator", "Winlator Mali", 2, "X server display copy")])
    patch_file(app_root, "java/com/winlator/star/ui/simple/LabAddGames.kt", [("Bannerlator", "Winlator Mali", 2, "Steam library description")])
    patch_file(app_root, "java/com/winlator/star/ui/AppDrawer.kt", [
        ("https://github.com/The412Banner/Bannerlator", "https://github.com/worstpossibleuserlol/Winlator-Mali", 2, "repository and issue links"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/simple/LabCommunityPages.kt", [('listOf("BANNERLATOR")', 'listOf("COMMUNITY")', 1, "community source badge")])
    patch_file(app_root, "java/com/winlator/star/ui/screens/LogManagerScreen.kt", [("Bannerlator", "Winlator Mali", 10, "log manager descriptions")])
    patch_file(app_root, "java/com/winlator/star/MainActivity.kt", [
        ('text = "Bannerlator Bionic"', 'text = "Winlator Mali"', 1, "splash/app title"),
        ('AboutRow("The412Banner",    "Bannerlator")', 'AboutRow("The412Banner",    "Winlator Mali")', 1, "About attribution label"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/deck/DeckInGame.kt", [
        ("The game closes and Bannerlator saves and syncs as usual.", "The game closes and Winlator Mali saves and syncs as usual.", 1, "Deck exit confirmation"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/deck/LabInGamePerf.kt", [
        ("Bannerlator asked for", "Winlator Mali asked for", 1, "refresh-rate explanation"),
        ('"Classic Bannerlator overlay."', '"Classic Winlator Mali overlay."', 1, "classic overlay description"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/screens/GamesWallScreen.kt", [
        ('"Bannerlator"', '"Winlator Mali"', 1, "logged-out identity"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/screens/XmbAddGameDialogs.kt", [
        ("Bannerlator's Steam store", "Winlator Mali's Steam library", 2, "XMB Steam library copy"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/screens/GameActionsHost.kt", [
        ("Bannerlator's Steam store", "Winlator Mali's Steam library", 2, "game action library copy"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/simple/SimpleLayouts.kt", [
        ('Text("Bannerlator"', 'Text("Winlator Mali"', 1, "Simple layout header"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/simple/LabContents.kt", [
        ('Downloads › bannerlator (default)', 'Downloads › Winlator Mali (legacy folder)', 1, "save-folder label"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/simple/LabContentsLinux.kt", [
        ('"Bannerlator Proton (ARM64)"', '"Winlator Mali Proton (ARM64)"', 1, "Proton list label"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/screens/XmbGameTools.kt", [
        ("in Download/Bannerlator/game saves yet.", "in Winlator Mali's legacy game-saves folder yet.", 1, "backup empty-state label"),
    ])

    # Replace the old display brand throughout the Android UI source tree.
    # FmOps is excluded because its second occurrence is the on-disk legacy folder name.
    ui_root = app_root / "app" / "src" / "main" / "java" / "com" / "winlator" / "star" / "ui"
    if not ui_root.is_dir():
        raise SystemExit(f"Android UI source directory is missing: {ui_root}")
    changed_ui_files = 0
    changed_ui_terms = 0
    preserved_path_file = (ui_root / "files" / "FmOps.kt").resolve()
    for source_file in ui_root.rglob("*"):
        if not source_file.is_file() or source_file.suffix not in {".kt", ".java"}:
            continue
        if source_file.resolve() == preserved_path_file:
            continue
        source_text = source_file.read_text(encoding="utf-8")
        count = source_text.count("Bannerlator")
        if count:
            changed_ui_files += 1
            changed_ui_terms += count
            source_file.write_text(source_text.replace("Bannerlator", "Winlator Mali"), encoding="utf-8")

    # Check the folder tile label changed without moving the legacy data directory.
    fm_ops = preserved_path_file.read_text(encoding="utf-8")
    expected_fm = 'Triple("Winlator Mali", HomeIcons.folder, File(internal, "Bannerlator"))'
    if fm_ops.count(expected_fm) != 1:
        raise SystemExit("legacy file-manager folder path or display label changed unexpectedly")
    fm_ops_hits = [line.strip() for line in fm_ops.splitlines() if "Bannerlator" in line]
    if len(fm_ops_hits) != 1:
        raise SystemExit("unexpected old-brand references in file-manager code")

    remaining_ui = []
    for source_file in ui_root.rglob("*"):
        if not source_file.is_file() or source_file.suffix not in {".kt", ".java"}:
            continue
        if source_file.resolve() == preserved_path_file:
            continue
        if "Bannerlator" in source_file.read_text(encoding="utf-8"):
            remaining_ui.append(source_file.relative_to(ui_root).as_posix())
    if remaining_ui:
        raise SystemExit("visible UI branding remains in: " + ", ".join(remaining_ui))

    # Keep legacy internal folder names, service IDs and upstream source attribution unchanged.
    icon_root = source_root / "branding" / "winlator-icon" / "app" / "src" / "main" / "res"
    app_res = app_root / "app" / "src" / "main" / "res"
    if not icon_root.is_dir():
        raise SystemExit(f"original Winlator icon source is missing: {icon_root}")
    copied = 0
    for src in icon_root.rglob("*"):
        if src.is_file():
            dst = app_res / src.relative_to(icon_root)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied += 1
    expected_icon = app_res / "mipmap-xxxhdpi" / "ic_launcher.png"
    if copied != 18 or not expected_icon.is_file():
        raise SystemExit(f"launcher icon copy incomplete: copied {copied} files")

    print("Prepared Winlator Mali 1.0.0 Pre-Alpha")
    print("  applicationId: com.winlator.mali")
    print("  app label: Winlator Mali")
    print("  versionCode: 1000")
    print("  versionName: 1.0.0 Pre-Alpha")
    print(f"  original Winlator launcher resources copied: {copied}")
    print(f"  localized resource files rebranded: {translated_files} ({translated_terms} text matches)")
    print(f"  additional UI files rebranded: {changed_ui_files} ({changed_ui_terms} text matches)")
    print("  visible UI branding audit: passed (legacy storage path preserved)")
    print("  visible UI headings, help text, and app links rebranded")


if __name__ == "__main__":
    main()
