# PanVK source reference

Pinned to [JimVulkan/mali-panvk](https://github.com/JimVulkan/mali-panvk), commit `58f2c55854bd48b18df756edb11f187af9cd2fde` (MIT).

The pinned README describes a PanVK Android port using the existing Arm kbase kernel driver. Its support table includes Bifrost, first-generation Valhall, and Valhall / fifth-generation CSF families.

Mali-G610 is listed in the architecture table but explicitly marked untested. Therefore:
- keep the OEM driver as default;
- do not auto-select PanVK for G610;
- verify ABI, Android linker compatibility, Vulkan extensions, and renderer stability on each device;
- preserve logs and an OEM-driver fallback.

No driver binary is bundled and no UI files are changed.
