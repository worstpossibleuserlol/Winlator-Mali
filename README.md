<p align="center">
  <img src="logo.png" width="376" height="128" alt="Winlator" />
</p>

# Winlator Mali

**Version 1.0.0 Pre-Alpha** — an ARM64 Android Windows-app and PC-game environment built on selected Winlator and PC-emulation fork work, with a Mali-focused compatibility track.

## Pre-Alpha contents

- Steam sign-in, owned-game sync, Steam Store and dedicated Steam Library.
- Windows Steam client integration and game shortcuts from the selected app source.
- Epic Games sign-in, Epic catalog/store, owned-game sync and dedicated Epic Library.
- Upstream GOG and Amazon integrations where supported by the selected source.
- Wine/Proton, Box64/ARM64EC, DXVK/VKD3D, X11/Wayland and Mali/PanVK settings surfaces inherited from the full selected app source.
- Mali diagnostics, a Mali-G610 MC2 target profile and an evidence-gated compatibility test matrix.
- Selected fork source references collected in `references/forks/` and described in the branch index.

## Release

- App label: **Winlator Mali**
- Package: `com.winlator.mali`
- Version: `1.0.0 Pre-Alpha`
- APK: `Winlator_Mali_1.0.0.apk`
- ZIP: `Winlator_Mali_1.0.0.zip`

The build workflow rebrands the pinned Bannerlator app source, applies the original Winlator launcher icon, and packages the standard ARM64 release variant. The ZIP includes the APK and release/source-reference notes.

## Mali compatibility status

The Infinix Note Edge (X6887, Dimensity 7100, Mali-G610 MC2, Android 16) is a target profile, **not a tested device**. The OEM graphics driver remains the default. Experimental PanVK sources are references only; this repository does not auto-install or bundle a custom driver.

## Source selection and licenses

The complete app source is pinned to [The412Banner/Bannerlator](https://github.com/The412Banner/Bannerlator/tree/8b118469563c46304eb23f6015e311d906aa3604) (GPL-3.0), then rebranded by the release preparation script in this repository. The other selected Winlator, Mali, PanVK, GameNative and supporting forks remain separate source references with their own licenses and notices. See [the branch index](docs/BRANCH_INDEX.md), [release notes](docs/releases/1.0.0-pre-alpha.md), and [.gitmodules](.gitmodules).

## Build

The release branch's GitHub Actions workflow builds the pinned app source using its ARM64 native build pipeline, verifies the APK package identity and signature, and publishes both requested files as a pre-release.

This is a pre-alpha build. Successful host-side checks do not prove compatibility with a specific Mali phone or Windows game.
