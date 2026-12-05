# MineGraph-bilibili / panvk-Android — G610 reference

- Repository: https://github.com/MineGraph-bilibili/panvk-Android
- Pinned upstream ref: `G720,G715,G710,G615,G610-fix`
- Pinned commit: `703db0ebb9afb2c97ae31f24dba5981c7c765fc1`
- Parent project: `wonderkast02/panvk-g720-kbase-csf`
- GitHub license metadata: no single repository license was identified. The tree is a Mesa/PanVK-based source snapshot with multiple license files; review the individual source files and dependency notices before copying.

## Relevant G610 work in the pinned history

- Commit `851a4743a95b29e94816e9a9e796f55930d5124e` describes enabling Kbase/CSF support for Mali-G720, G715, G710, G615 and G610 on Android, including GPU model detection and Android buffer/WSI work.
- Pinned commit `703db0ebb9afb2c97ae31f24dba5981c7c765fc1` changes BCn emulation to check each compressed format individually. Its commit message specifically discusses Mali-G610/v10 hardware support for BC1–3 and emulation for missing BC4–7 formats, with Vulkan format features exposed for VKD3D-Proton compatibility.
- The change is relevant to BCn texture creation and Direct3D 12/VKD3D-Proton format capability checks.

## Important evidence limit

The repository's public beta notes identify a Mali-G715 MC11 test device, while the README's reference-platform table names Mali-G720 MC8. The pinned BCn patch explicitly discusses Mali-G610, and the earlier history lists G610 among targeted Kbase/CSF GPUs, but the evidence inspected here does **not** establish a successful end-to-end test on the Infinix Note Edge or on its exact Mali-G610 MC2 / Dimensity 7100 kernel.

Treat this as a source-code research reference, not a validated driver for the phone. Kbase/CSF kernel interfaces, memory import behavior, display integration, Android API level and GPU stepping can vary between devices.

## Driver policy

- Do not bundle the upstream release binary in this repository.
- Do not install, select, or autoload this driver by default.
- Keep the OEM system Mali driver as the default.
- Any future experiment must be opt-in, recoverable, and accompanied by logs, exact device/kernel details, checksums and real-device test evidence.
- Do not mark the Infinix Note Edge as supported until it has passed documented Vulkan, graphics, stability and game tests.

## Licensing and reuse

The GitHub repository does not declare one root SPDX license. The source contains Mesa and other upstream components with multiple licensing terms. Keep upstream provenance and notices intact; inspect the exact files and subcomponents before porting or redistributing code.

## Verification

Verified the upstream repository, target ref, pinned commit and commit description. This integration adds only a Git submodule reference and documentation. It does not package or execute a driver, build Mesa, build an APK, or claim runtime/device compatibility.
