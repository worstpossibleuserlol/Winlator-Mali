# faux123 / PanVK Faux123 Driver (ACE)

- Repository: https://github.com/faux123/panvk-faux123-driver-ace
- Pinned ref: `main`
- Pinned commit: `ede12d4ddb6c355ca96e127b5c2b58648877e19c`
- License signal: repository metadata is `NOASSERTION`; do not redistribute or port code until the license is clarified.

## Important compatibility evidence

The project describes itself as early, experimental, and nonconformant. Its reported Mali-G610 test device is a GameForce Ace with Rockchip RK3588S, Mali-G610 MC4, Android 13, and a specific vendor-kernel setup. The author reports limited game testing and warns that other Mali-G610 devices are untested.

This is not evidence of compatibility with the Infinix Note Edge (Dimensity 7100 / Mali-G610 MC2). Kernel, memory-buffer, display, and OEM-driver differences matter.

## Useful areas to evaluate

- Driver package metadata and release tracking.
- Explicit device/kernel matching before offering a driver.
- Driver diagnostics that can fail closed and preserve the system driver.

## Integration boundary

This branch is reference-only. The driver is not bundled, installed, selected, or loaded by Winlator Mali. OEM system graphics driver remains the default.
