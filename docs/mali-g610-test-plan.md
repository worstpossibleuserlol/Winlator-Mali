# Mali-G610 compatibility test plan

Target profile: `infinix-x6887-dimensity-7100-mali-g610-mc2`

This is a result-tracking framework, not a compatibility certification. Every test starts as `not-run`. A test may only be marked `passed` or `failed` when it has matching evidence captured on the exact target device.

## Test sequence

1. **Device inventory:** confirm the actual device model, SoC and GPU renderer. A marketing name or assumed GPU variant is not enough.
2. **EGL/OpenGL ES:** capture the active implementation and version.
3. **Vulkan information:** probe the actual loader, physical device, API version and extension list.
4. **Vulkan smoke test:** run a minimal instance/device/off-screen rendering test.
5. **Wine window test:** verify basic Windows application startup and window drawing.
6. **DXVK / D3D11:** test only after Vulkan probing and baseline smoke tests pass.
7. **VKD3D-Proton / D3D12:** record required format features and logs; do not infer support from a PanVK commit message.
8. **Stability:** repeat launch/exit and suspend/resume checks.

## Evidence requirements

For each completed test, attach an evidence object containing:

- exact profile ID;
- date in ISO `YYYY-MM-DD` format;
- Android build;
- active GPU renderer and driver version;
- Winlator Mali app version;
- result matching the test status (`passed` or `failed`);
- a log reference and a short summary.

Do not upload private device identifiers, account details or unrelated personal data in logs. Redact serial numbers and other unique identifiers before sharing.

## Safety and driver policy

- Keep the OEM system graphics driver selected for baseline testing.
- Do not install or autoload experimental GPU drivers as part of this test plan.
- A custom driver experiment requires a separate, explicit opt-in, a recoverable fallback and its own evidence record.
- Stop a test when the device becomes unstable; do not mark the test as passed.
- A successful Vulkan smoke test does not prove DXVK or VKD3D compatibility.

## Validation

Run:

```sh
python tools/validate_mali_test_matrix.py
python -m unittest tests.test_validate_mali_test_matrix
```

The validator checks the evidence structure and blocks unsupported pass/fail claims. It does not run GPU tests or verify the truth of uploaded logs.
