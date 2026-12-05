# Winlator Ludashi source reference

Pinned source: [StevenMXZ/Winlator-Ludashi](https://github.com/StevenMXZ/Winlator-Ludashi/tree/5.0)

- Branch: `5.0`
- Pinned commit: `3c19563f7c2ed1674d1008f41f9ce7f754fc75be`
- Repository license: GPL-3.0 (as declared by the 5.0 source README)

## Feature candidates

1. Per-shortcut settings isolation. The pinned head commit changes shortcut settings so a game's overrides do not silently rewrite container defaults.
2. Controller/XInput improvements and controller profile assets.
3. FEXCore / Arm64EC container support as an optional runtime path.
4. Graphics and device diagnostics. The project credits read-only KGSL GPU-load monitoring adapted from Bannerlator.
5. Game-library and Steam-related work, including download controls and owned-DLC installation.

## Porting boundaries

- Do not replace the app submodule wholesale. This repository keeps the official app and native renderer submodules as its foundation.
- KGSL monitoring is Adreno/KGSL-specific. It is not a Mali GPU-load implementation and must not be presented as one.
- FEXCore/Arm64EC needs runtime, ABI, packaging, and container compatibility work; copying a version selector alone is not sufficient.
- Do not copy GPL-3.0 source into the LGPL-2.1 upstream project without reviewing the resulting distribution and licensing obligations.
- No activity, layout, drawable, or other UI files are changed by this reference branch.

## Integration plan

Start with isolated shortcut configuration and controller regression tests. Treat Steam functionality and GPU sampling as separate projects requiring independent security, compatibility, and license reviews.
