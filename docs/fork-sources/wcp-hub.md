# Winlator WCP Hub source reference

Pinned source: [Arihany/WinlatorWCPHub](https://github.com/Arihany/WinlatorWCPHub)

- Branch: `main`
- Pinned commit: `20889bb06a0d80db0056bdb1923012bffcbc3e7f`
- Repository license metadata: **NOASSERTION** (no declared SPDX license was available during review).

## Feature

A source-aware WCP component catalogue for packages such as DXVK, FEXCore, and VKD3D-Proton. The pinned upstream `pack.json` is recorded in `components/wcp-hub-source.json`. A local validator catches malformed entries, duplicate records, and non-HTTPS or non-GitHub download URLs.

## Boundaries

- This branch references the upstream catalogue; it does not download, install, or bundle runtime binaries.
- Verify package hashes, signatures, ABI, architecture, version compatibility, and release provenance before implementing an installer.
- The hub had no declared SPDX license at the pinned revision. Do not copy or redistribute its scripts, binaries, or catalogue contents until the license is clarified.
- Package availability does not imply device compatibility.

No UI files are changed.
