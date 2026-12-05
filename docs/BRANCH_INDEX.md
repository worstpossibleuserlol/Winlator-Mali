# Winlator Mali branch index

The release branch combines reviewed fork references, the selected upstream app source and Mali-G610 profile/test work. `main` remains untouched.

| Branch | Added source / feature |
|---|---|
| `integration/winlator-ludashi` | Pinned Winlator Ludashi source and feature/licensing review |
| `integration/ar37-mali` | Pinned Mali-focused Winlator source and conservative driver policy |
| `integration/mali-panvk` | Pinned PanVK source and Mali-G610 capability status |
| `integration/wcp-components` | Pinned WCP Hub source and offline catalogue validator |
| `feature/mali-diagnostics` | Read-only Android graphics inventory and tests |
| `integration/guna-mali` | Pinned WinlatorMali source and final-release feature review |
| `integration/mali-plus` | Pinned WinlatorMaliPlus source and renderer/runtime feature review |
| `integration/bannerlator` | Pinned Winlator Mali continuation and compatibility-data review |
| `integration/gamenative-mali` | Pinned GameNative-Mali architecture reference |
| `integration/panvk-g610` | Pinned experimental G610 PanVK driver reference; not enabled |
| `integration/panvk-kbase` | Pinned PanVK kbase Android reference; G610 remains untested upstream |
| `integration/malibridge` | Pinned MaliBridge architecture and licensing review |
| `integration/adobefix` | Pinned WinlatorMali-AdobeFix source with X-server/Adobe compatibility review |
| `integration/panvk-android` | Pinned PanVK Android G610/BCn patch history; experimental, not enabled |
| `device/mali-g610-profile` | Data-only Infinix X6887 / Dimensity 7100 / Mali-G610 MC2 profile |
| `test/mali-g610-compatibility` | Evidence-gated compatibility matrix and validator for G610 device tests |
| `ui/bannerlator` | Complete Winlator Mali app source selected for Deck/Lab/XMB and store/library UI |
| `integration/all-selected-forks` | Combined fork references, diagnostics, validators, profile/catalog scaffolding and CI |
| `release/1.0.0-pre-alpha` | Combined pre-alpha release source, app rebrand, original Winlator icon and release workflow |

## Release combination

- The complete Winlator Mali app is pinned as the `app` submodule at `8b118469563c46304eb23f6015e311d906aa3604`.
- The other selected fork references remain under `references/forks/`; their code is not indiscriminately copied into the app.
- Steam Library and Epic Library/store features are present in the selected app source.
- tools/mali_gpu_report.py provides a read-only, no-root graphics inventory for Android shell environments.
- mali/device-profiles/infinix-x6887-g610-mc2.json records the X6887 target while keeping the OEM driver as default.
- mali/compatibility/g610-test-matrix.json tracks eight tests; tools/validate_mali_test_matrix.py requires matching device evidence for pass/fail results.
- mali/driver-matrix.json and mali/panvk-capabilities.json record driver architecture notes without treating an architecture listing as a G610 device test.
- tools/validate_mali_driver_matrix.py checks OEM-default and experimental-driver safety rules.
- tools/validate_wcp_catalog.py checks WCP catalogue structure/URLs; it never downloads or installs runtime packages.
- Custom drivers remain disabled by default; these tools do not claim to be an in-app diagnostics screen.
- The Infinix Note Edge X6887 remains `untested`.

## Safety and compatibility boundaries

- OEM Android graphics drivers remain the default.
- Experimental PanVK sources are references only; no driver is bundled, installed or automatically selected.
- A GPU family name does not establish Vulkan, DXVK or VKD3D compatibility.
- Passing host-side metadata/unit tests does not establish device compatibility.
- No physical Infinix Note Edge test has been recorded.

## Licensing

The Winlator Mali app source is GPL-3.0. Every external fork retains its own license and notices. The submodules are pinned references and are not blanket permission to copy or redistribute all nested content. Preserve notices and review file-level licenses before porting code.
