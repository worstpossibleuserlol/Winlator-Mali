# Mali-G610 driver policy

## Default

Winlator Mali uses the device's OEM Android graphics driver as the default. Experimental driver stacks are never selected automatically. The driver matrix requires a runtime Vulkan probe before Vulkan support is described as available.

## PanVK source status

The pinned PanVK source includes Mali-G610 in an architecture support row but marks G610 as untested. An architecture listing is not a device test and is not a compatibility guarantee.

## Per-device evidence

Before any GPU receives a tested status, record the exact device model, GPU renderer, Android build, active driver version, Vulkan API and extensions, test version, logs and repeatable results. Do not infer support from the GPU model or from another phone using the same GPU family.

## Recovery

Do not replace the OEM driver as part of the default path. Any later experimental driver workflow must be explicit opt-in, independently validated, and provide a recoverable path back to the vendor driver.
