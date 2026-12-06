<p align="center">
  <img src="logo.png" width="376" height="128" alt="Winlator Mali" />
</p>

# Winlator Mali

**Version 1.0.1 Pre-Alpha** — an ARM64 Android Windows-app and PC-game environment built on selected Winlator and PC-emulation fork work, with a Mali-focused compatibility track.

## Pre-Alpha contents

- Steam sign-in, owned-game sync, Steam Store and dedicated Steam Library.
- Windows Steam client integration and game shortcuts from the selected app source.
- Epic Games sign-in, Epic catalog/store, owned-game sync and dedicated Epic Library.
- Upstream GOG and Amazon integrations where supported by the selected source.
- Wine/Proton, Box64/ARM64EC, DXVK/VKD3D, X11/Wayland and Mali/PanVK settings surfaces inherited from the full selected app source.
- Bundled Valve Proton 11.0-2 ARM64EC Windows runtime (WCP, versionCode 19), installed automatically and set as the one-time default for new ARM64EC containers.
- Improved Mali detection that can identify the GPU from Vulkan, readable driver metadata, or a known SoC even when Android hides `/dev/mali0` from the app.
- Clear Mali driver guidance in the first-container wizard and device diagnostics: keep the OEM driver as the baseline; Turnip is Adreno-only.
- An Infinix X6887 / Dimensity 7100 / Mali-G610 MC2 device profile, with the OEM driver as default and no assumed Vulkan support.
- An eight-test G610 compatibility matrix and validator requiring matching real-device evidence before a result can be marked passed or failed.
- A Mali driver matrix and PanVK capability record that distinguish architecture listing from real-device testing and prevent G610 auto-selection.
- Offline-first first-container setup: installed Wine/Proton, DXVK, VKD3D and FEXCore layers remain selectable without an internet connection; bundled Proton 11 ARM64EC is imported before the wizard reads the local layer list.
- A WCP component-catalogue validator that checks release-asset URLs and malformed/duplicate records without downloading or installing packages.
- Selected fork source references collected in `references/forks/` and described in the branch index.

## Release

- App label: **Winlator Mali**
- Package: `com.winlator.mali`
- Version: `1.0.1 Pre-Alpha`
- APK: `Winlator_Mali_1.0.1.apk`

The release workflow rebuilds the pinned ARM64 app source with Winlator Mali branding, verifies the package ID, version, label and APK signature, then publishes one direct APK asset. GitHub Actions may wrap its downloadable artifact in a transport ZIP, but that artifact contains only the APK—there is no project ZIP inside it.

## Mali diagnostic tools

`tools/mali_gpu_report.py` is a repository-side read-only inventory tool for environments that expose Android `getprop` and `dumpsys SurfaceFlinger`; use `--output /sdcard/Download/mali-report.json` to save a shareable JSON report atomically. `tools/validate_mali_driver_matrix.py` cross-checks the device profile, driver matrix and PanVK capability metadata. `tools/validate_wcp_catalog.py` validates a supplied WCP catalogue without fetching or installing packages. These are diagnostics and safety checks, not new in-app screens or Vulkan conformance tests.

## Build from GitHub Actions

Open **Actions → Winlator Mali 1.0.1 Pre-Alpha Build → Run workflow**, select `release/1.0.0-pre-alpha`, and start the run. The workflow uploads a single `.apk` file and publishes the same direct APK asset on the pre-release.

## Mali compatibility status

The Infinix Note Edge (X6887, Dimensity 7100, Mali-G610 MC2, Android 16) is a target profile, **not a tested device**. The OEM graphics driver remains the default. Experimental PanVK sources are references only; this repository does not auto-install or bundle a custom driver.

## Source selection and licenses

The complete app source is pinned to [The412Banner/Bannerlator](https://github.com/The412Banner/Bannerlator/tree/8b118469563c46304eb23f6015e311d906aa3604) (GPL-3.0), then rebranded by the release preparation script in this repository. The other selected Winlator, Mali, PanVK, GameNative and supporting forks remain separate source references with their own licenses and notices. See [the branch index](docs/BRANCH_INDEX.md), [release notes](docs/releases/1.0.1-pre-alpha.md), and [.gitmodules](.gitmodules).

## Build

The release branch's GitHub Actions workflow can run on push or manually. It runs the Mali metadata/unit checks, builds the ARM64 app, verifies its identity and signature, reports the APK SHA-256, and publishes only `Winlator_Mali_1.0.1.apk`.

This is a pre-alpha build. Successful host-side checks do not prove compatibility with a specific Mali phone or Windows game. User-facing app labels and localized help copy are rebranded at build time; legacy internal folder names, service identifiers and upstream license attribution are deliberately preserved.


## 1.0.1 Mali and usability fixes

- Mali GPU identification no longer requires `/dev/mali0` to be readable by the application.
- The first-container wizard loads installed layers before relying on the remote catalog, so an offline device can still use its bundled Proton and already-installed components.
- Already-installed Proton packages are reused by normalized version identity instead of being downloaded/imported again.
- Mali users see an explicit OEM-driver / Turnip compatibility note during first-container setup and in copied device diagnostics.
- The Android build extracts Proton from the finished APK and verifies its size and SHA-256 after packaging.
- The Infinix X6887 / Mali-G610 MC2 profile remains untested on physical hardware; no experimental driver is auto-selected.
