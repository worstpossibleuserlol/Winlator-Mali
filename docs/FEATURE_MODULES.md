# Backend feature modules

This branch adds testable project infrastructure without choosing or changing an app UI. These tools are standalone Python utilities; the Android app does not call them yet.

## 1. GPU inventory comparison

Run `python tools/compare_gpu_reports.py --before old.json --after new.json` to compare two schema-version-1 reports produced by `tools/mali_gpu_report.py`. It reports changed device/graphics properties and added/removed visible driver candidates. It does not interpret a difference as a compatibility or performance improvement.

## 2. Evidence-based device compatibility matrix

`data/device-compatibility.json` is the machine-readable device support register. `python tools/validate_device_matrix.py` checks required fields, unique device IDs, HTTPS evidence, and whether a `tested` status has an actual `device-test` record. The Infinix Note Edge target is deliberately `untested`.

## 3. Runtime metadata catalogue

`data/runtime-catalog.json` is an initially empty metadata catalogue. `python tools/validate_runtime_catalog.py` checks source URLs, architecture/kind/status values, licensing labels, unique IDs, and SHA-256 formatting when a checksum is recorded. The validator does not fetch, install, unpack, or execute packages. Empty means no runtime binary has been cleared for distribution.

## 4. Declarative per-game profiles

`data/game-profiles.json` starts empty. `python tools/validate_game_profiles.py` validates a limited set of renderer/translation/settings fields and requires HTTPS evidence for profiles marked `tested`. Arbitrary shell commands, custom executable hooks, and unknown setting keys are rejected.

## 5. Continuous checks

The branch workflow compiles the Python tools, runs unit tests, and validates all three metadata catalogues. It is a backend check only; it does not build the Android APK.

## Explicit non-goals

- No UI layout or visual style is selected.
- No custom GPU driver is bundled, installed, or selected.
- No unsupported device is labelled compatible.
- No third-party runtime binary is redistributed.
- No game profile is presented as tested without evidence.
