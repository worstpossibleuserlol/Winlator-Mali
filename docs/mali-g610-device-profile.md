# Mali-G610 MC2 device profile

This branch adds a data-only profile for the Infinix Note Edge (X6887) configuration recorded by the project: MediaTek Dimensity 7100, Arm Mali-G610 MC2 and Android 16 (API 36).

## Profile behavior

- Matches the exact model and GPU family before selecting the device-specific profile.
- Treats the MC2 variant as descriptive metadata; it does not infer Vulkan API support, extensions, shader features, clocks or driver compatibility.
- Keeps the OEM Android graphics driver as the default.
- Leaves custom-driver loading and automatic driver switching disabled.
- Requires runtime Vulkan probing before Vulkan capabilities are displayed or used.
- Falls back to a generic Mali profile if the identity cannot be confirmed.

## Runtime values

GPU renderer, driver version, EGL/GLES information and Vulkan information are deliberately empty until collected on a real device. The profile's hardware identity is user-reported and must be checked against the read-only graphics inventory before use.

## Compatibility status

**Untested.** This profile does not claim that Winlator Mali, PanVK, DXVK or VKD3D works on this handset. It changes no app UI, renderer, driver, or runtime package.

## File

- `mali/device-profiles/infinix-x6887-g610-mc2.json`
