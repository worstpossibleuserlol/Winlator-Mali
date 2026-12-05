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
| `integration/all-selected-forks` | All selected references, diagnostics, evidence validators, profile/catalog scaffolding, and CI |

## Safety and compatibility boundaries

- The official app, Vortek, and Gladio submodules remain the project foundation.
- External projects are pinned Git submodules under `references/forks/`; they are not merged into the app source.
- No Android activity, layout, drawable, theme, or other UI source has been changed. No UI has been selected.
- The Infinix Note Edge (X6887, Dimensity 7100, Mali-G610 MC2, Android 16) is recorded as an untested target. This repository does not claim the app or any custom driver works on it.
- The experimental Faux123 PanVK driver has narrow upstream test evidence on a different Mali-G610 device/kernel. It is not bundled, installed, or enabled.
- The PanVK kbase project marks Mali-G610 untested. OEM system graphics driver remains the default.
- Every device status marked `tested` must have a device-test evidence record. External architecture reports cannot be promoted to device-tested status.
- Runtime catalog entries are metadata only. No runtime or driver package is downloaded, unpacked, or executed by these tools.
- Game profiles are declarative settings only; arbitrary shell commands and executable hooks are rejected.

## Licensing

The source notes under `docs/fork-sources/` identify the license signal and reuse risks for each upstream. A pinned submodule is a research reference, not permission to copy or redistribute code. Review each repository, nested dependency, release asset, and applicable notice before a port.

## Verification status

Python unit tests and metadata validators are included in this branch. The branch's local Python checks are run before publishing. Android-device testing, renderer integration, and APK compilation have not been performed by these documentation/tooling commits.
