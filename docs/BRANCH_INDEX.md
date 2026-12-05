# Winlator Mali branch index

All integration branches are based on the clean official Winlator source snapshot unless stated otherwise. `main` is intentionally untouched. The source branches pin one external project each; the combined review branch collects the references and backend-only engineering tools.

| Branch | Added source / feature |
|---|---|
| `integration/winlator-ludashi` | Pinned Winlator Ludashi source and feature/licensing review |
| `integration/ar37-mali` | Pinned Mali-focused Winlator source and conservative driver policy |
| `integration/mali-panvk` | Pinned PanVK source and Mali-G610 capability status |
| `integration/wcp-components` | Pinned WCP Hub source and offline catalogue validator |
| `feature/mali-diagnostics` | Read-only Android graphics inventory and tests |
| `integration/guna-mali` | Pinned WinlatorMali source and final-release feature review |
| `integration/mali-plus` | Pinned WinlatorMaliPlus source and renderer/runtime feature review |
| `integration/bannerlator` | Pinned Bannerlator continuation and compatibility-data review |
| `integration/gamenative-mali` | Pinned GameNative-Mali architecture reference |
| `integration/panvk-g610` | Pinned experimental G610 PanVK driver reference; not enabled |
| `integration/panvk-kbase` | Pinned PanVK kbase Android reference; G610 remains untested upstream |
| `integration/malibridge` | Pinned MaliBridge architecture and licensing review |
| `integration/adobefix` | Pinned WinlatorMali-AdobeFix source with X-server/Adobe compatibility review |
| `integration/panvk-android` | Pinned PanVK Android G610/BCn patch history; experimental, not enabled |
| `device/mali-g610-profile` | Data-only Infinix X6887 / Dimensity 7100 / Mali-G610 MC2 profile |
| `test/mali-g610-compatibility` | Evidence-gated compatibility matrix and validator for G610 device tests |
| `integration/all-selected-forks` | All selected references, diagnostics, evidence validators, profile/catalog scaffolding, and CI |

## Safety and compatibility boundaries

- The official app, Vortek, and Gladio submodules remain the project foundation.
- External projects are pinned Git submodules under `references/forks/`; they are not merged into the app source.
- No Android activity, layout, drawable, theme, or other UI source has been changed by these source-reference integrations.
- The Infinix Note Edge (X6887, Dimensity 7100, Mali-G610 MC2, Android 16) remains untested by this repository. No app or custom-driver compatibility claim is made for it.
- The new device profile is metadata only. It keeps the OEM graphics driver as the default and does not infer Vulkan capabilities from the GPU name.
- The new G610 test matrix starts all tests as `not-run`; pass/fail status requires evidence captured on the exact target profile.
- The experimental Faux123 PanVK driver remains a source reference only.
- The PanVK Android history contains commits targeting G610 Kbase/CSF and per-format BCn fixes, but its public beta evidence identifies G715/G720 reference devices; successful G610 device operation is not established. It is not bundled or enabled.
- The PanVK kbase project marks Mali-G610 untested. OEM system graphics driver remains the default.
- Every device status marked `tested` must have a device-test evidence record. External source commits cannot be promoted to device-tested status.
- Runtime catalog entries are metadata only. No runtime or driver package is downloaded, unpacked, or executed by these tools.
- Game profiles are declarative settings only; arbitrary shell commands and executable hooks are rejected.

## Licensing

The source notes under `docs/fork-sources/` identify the license signal and reuse risks for each upstream. A pinned submodule is a research reference, not permission to copy or redistribute code. Review each repository, nested dependency, release asset, and applicable notice before a port.

## Verification status

Repository refs, branches and pinned commit identities are checked when added. Python unit tests and metadata validators are included in this branch. Android-device testing, renderer integration, and APK compilation are not performed by these source-reference commits.
