# Winlator Mali branch index

The default `main` branch stays on the clean official Winlator source snapshot. Reference and feature branches are kept separate so experimental source integrations do not silently replace the default app.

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
| `ui/bannerlator` | Selected Bannerlator Lab + Deck/XMB UI, using its complete pinned app source as an isolated app-module variant |

## UI selection

The `ui/bannerlator` branch is the selected UI experiment. Its `app` submodule is pinned to The412Banner/Bannerlator at `8b118469563c46304eb23f6015e311d906aa3604`. This deliberately uses the complete Bannerlator project rather than copying Compose screens without their navigation, state, assets, and supporting code.

The selected interface family includes Bannerlator's Lab home and game library, plus its Deck/XMB navigation and controller-oriented surfaces. The source project uses Jetpack Compose and Material 3.

This is a full app-source variant, not yet a minimal UI-only port. Its standard flavor still identifies as `Bannerlator Bionic` with application ID `com.winlator.banner`; Winlator Mali rebranding has not been applied in this branch. The branch is for reviewing and validating the selected UI before any future rebrand or merge.

## Compatibility and safety boundaries

- `main` and `integration/all-selected-forks` remain unchanged by this UI selection.
- The original `vortek` and `gladio` references remain present at the root. Bannerlator carries its own application and native build structure; successful integration with those root references is not assumed.
- The Infinix Note Edge (X6887, Dimensity 7100, Mali-G610 MC2, Android 16) remains untested. No compatibility claim is made.
- Experimental PanVK G610 driver references are not bundled or enabled. OEM system graphics driver remains the default.
- Every device marked `tested` must have a device-test evidence record. External architecture reports cannot be promoted to device-tested status.
- Runtime catalog entries are metadata only. These tools do not download, unpack, or execute runtime or driver packages.
- Game profiles are declarative settings only; arbitrary shell commands and executable hooks are rejected.

## Licensing

Bannerlator's app source is GPL-3.0 and is included as a separate pinned submodule on `ui/bannerlator`. Its license and third-party notices remain in that submodule. The surrounding Winlator source and other submodules retain their own license terms; this branch does not relicense them. Review nested dependencies and notices before producing a distributable build.

## Verification status

The GitHub branch and app-submodule pin are verified. No APK build, Android-device test, or full Gradle/NDK build has been run for this branch. The existing metadata/unit-test tooling is inherited from `integration/all-selected-forks`; test success is not claimed here.
