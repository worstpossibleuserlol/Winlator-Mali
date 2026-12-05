# zenithblue-oss / PanVK kbase Android

- Repository: https://github.com/zenithblue-oss/panvk-kbase-android
- Pinned ref: `main`
- Pinned commit: `cf70e02b918e1864cbcd746a7fefa57b96c673ce`
- License note: build and patch scaffolding is described as MIT unless otherwise noted; Mesa and other upstream components retain their own licenses. Review the exact files before reuse.

## Useful areas to evaluate

- PanVK Vulkan driver experiments communicating with Android's proprietary Mali `mali_kbase` interface.
- PanProbe-style Vulkan feature, conformance, and performance diagnostics.
- Separating driver feature discovery from application compatibility claims.

## Important compatibility note

The project's README marks Mali-G610 as untested (along with several related GPU families). It does not establish support for the Infinix Note Edge or Dimensity 7100.

## Integration boundary

This branch only pins the source and documents possible diagnostic ideas. No driver is bundled or enabled, and no change is made to the device's system driver.
