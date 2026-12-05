# Winlator Mali source reference

Pinned source: [ar37-rs/winlator_mali](https://github.com/ar37-rs/winlator_mali)

- Branch: `main`
- Pinned commit: `aafe1abf1cb01d1d87af6cfcfe67bd863d7d75f4`
- Repository license: MIT

## What this source contributes

- Mali-focused Winlator configuration notes and tutorials.
- References to PanVK builds for Android's existing Mali kernel interface.
- A useful GPU-information implementation and device/configuration examples.
- A baseline for collecting reproducible Mali compatibility reports.

## Compatibility rules

- The project's own documentation points to separate PanVK work; it does not establish that every Mali GPU or every Android device works with PanVK.
- Mali-G610 is not marked as device-tested by the referenced PanVK README.
- Keep the OEM Vulkan driver as the default. Experimental drivers must be explicit opt-ins with a documented rollback path.
- Detect the renderer and driver at runtime. Never infer support only from a device marketing name.

No UI files are changed in this branch. The submodule is a pinned source reference, not a replacement for the official Winlator app submodule.
