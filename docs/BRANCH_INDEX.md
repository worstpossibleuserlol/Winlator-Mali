# Winlator Mali branch index

All branches in this index are based on the clean official Winlator source snapshot. `main` is intentionally untouched.

| Branch | Added source / feature |
|---|---|
| `integration/winlator-ludashi` | Pinned Winlator Ludashi source and a feature/licensing review |
| `integration/ar37-mali` | Pinned Mali-focused Winlator source and conservative driver policy |
| `integration/mali-panvk` | Pinned PanVK source and a Mali-G610 capability status record |
| `integration/wcp-components` | Pinned WCP Hub source, source manifest, and offline catalogue validator |
| `feature/mali-diagnostics` | Read-only Android graphics inventory script and unit tests |
| `integration/all-selected-forks` | Combined source references, backend tools, metadata, and tests |

## Important boundaries

- The official app, Vortek, and Gladio submodules remain unchanged.
- All additional forks are pinned Git submodules under `references/forks/`; they are not merged into the app source.
- No Android activity, layout, drawable, theme, or other UI source has been changed.
- The Mali graphics report is read-only. It reports available properties and visible driver filenames, not Vulkan conformance or game compatibility.
- PanVK lists Mali-G610 in its architecture table but marks that GPU untested. The OEM driver remains the default.
- Winlator WCP Hub's repository has no declared SPDX license at the pinned revision. It is kept as an external reference only; its source and packages are not copied or redistributed.
- The Winlator Ludashi source declares GPL-3.0. Any future code port requires a separate licensing review.

## Verification

The backend Python tools have local unit coverage. Android device testing and APK compilation have not been performed by these branches.
