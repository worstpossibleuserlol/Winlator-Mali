# GunaCharanTeja / WinlatorMali

- Repository: https://github.com/GunaCharanTeja/WinlatorMali
- Pinned ref: `bionic-mali-1.2`
- Pinned commit: `0411a4b602ed00d71bef52e6a7ccb82a8e709b1a`
- License signal: MIT in repository metadata; dependency licenses must be checked independently.
- Project status: README describes the 1.2.1 release as final and says development moved to DXML. Treat this as a historical/reference source, not an actively maintained upstream.

## Useful areas to evaluate

- Texture-format emulation and conversion paths, including cache behavior.
- Native EGL renderer integration.
- Upscaling and post-processing options such as FSR, SGSR, and FXAA.
- Frame-generation experiments such as ZeroFG.
- GPU telemetry and per-game configuration approaches.
- Input handling, artwork metadata, and save-management concepts.

## Integration boundary

This branch pins the upstream project only. No source files or binaries are copied into the app. Renderer and frame-generation features require separate ABI, device, performance, and licensing reviews. No feature is enabled by default and no UI has been selected.
