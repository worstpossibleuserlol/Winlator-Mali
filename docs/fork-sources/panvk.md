# PanVK for Mali source reference

Pinned source: JimVulkan/mali-panvk (upstream repository)

- Branch: main
- Pinned commit: 58f2c55854bd48b18df756edb11f187af9cd2fde
- Repository license: MIT

## Compatibility facts from the pinned source

The project describes a PanVK port for Android's existing Arm kbase driver. Its support table includes Bifrost, first-generation Valhall, and Valhall / fifth-generation command-stream-front-end GPUs.

For Mali-G610:
- Architecture family: Valhall / CSF, as grouped by the source support table.
- Architecture listing: present in the source support row.
- Device test status: **untested** in the pinned README.
- Winlator Mali default: retain the device's OEM driver; PanVK is experimental and must not be auto-selected.

## Runtime integration requirements

- Verify the driver package ABI and Android linker compatibility.
- Detect Vulkan availability and extensions from the actual runtime, not from static model strings.
- Preserve driver logs and expose a safe fallback to the vendor driver.
- Benchmark and test on each target GPU before changing any compatibility label.

No APK driver binary is bundled. No custom Mali driver is enabled by this metadata.
