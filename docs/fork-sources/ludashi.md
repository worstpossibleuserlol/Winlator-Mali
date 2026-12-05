# Winlator Ludashi source reference

Pinned to [StevenMXZ/Winlator-Ludashi](https://github.com/StevenMXZ/Winlator-Ludashi/tree/5.0), commit `3c19563f7c2ed1674d1008f41f9ce7f754fc75be`. The source README declares GPL-3.0.

Feature candidates: per-shortcut settings isolation, controller/XInput improvements and profiles, optional FEXCore/Arm64EC runtime support, graphics diagnostics, and Steam/game-library improvements.

Porting constraints:
- Keep official Winlator's app and renderer submodules as the foundation.
- Its KGSL GPU-load sampling is Adreno/KGSL-specific; it is not a Mali implementation.
- FEXCore/Arm64EC requires ABI, runtime, packaging, and container integration—not merely a selector.
- Review GPL-3.0 obligations before copying code into the upstream LGPL-2.1 project.
- This branch adds a pinned reference only; it does not alter any UI source.
