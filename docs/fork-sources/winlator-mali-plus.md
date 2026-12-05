# adesyaefull / WinlatorMaliPlus

- Repository: https://github.com/adesyaefull/WinlatorMaliPlus
- Pinned ref: `bionic-mali-1.2`
- Pinned commit: `57ba314210b1ca1ac1e0d98809d01921b0a83d59`
- License signal: mixed upstream/dependency licensing is described in project materials. Do not copy code until each component's exact license and notices are reviewed.

## Useful areas to evaluate

- Optional Vulkan host-renderer and scanout paths.
- Frame-generation integrations such as LSFG / Win-FG.
- Wrapper catalogue and package metadata browser patterns.
- PanVK release metadata, checksums, and package verification.
- Per-game graphics settings and shortcut metadata.
- Steam-related runtime integration.

## Integration boundary

The project contains UI and renderer work, but this branch is reference-only. No UI files, runtime packages, or binaries are imported. Backend metadata ideas may be assessed independently; Vulkan and frame-generation support must remain opt-in until tested on the exact device/kernel/driver combination.
