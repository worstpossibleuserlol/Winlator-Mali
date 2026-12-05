# WCP component catalogue source reference

Pinned source: Arihany/WinlatorWCPHub (upstream repository)

- Branch: main
- Pinned commit: 20889bb06a0d80db0056bdb1923012bffcbc3e7f
- Repository license metadata: **NOASSERTION** (no declared SPDX license was available during review).

## Feature

A source-aware WCP component catalogue for packages such as DXVK, FEXCore and VKD3D-Proton. The pinned source metadata is recorded in components/wcp-hub-source.json. The local validator catches malformed entries, duplicate records and URLs that are not direct HTTPS GitHub release assets.

## Boundaries

- This is an external reference; the catalogue is not connected to the Android app.
- The validator accepts a local catalogue supplied by the user and performs no network requests.
- It does not download, verify, install or bundle runtime binaries.
- Verify package hashes, signatures, ABI, architecture, version compatibility and release provenance before implementing an installer.
- The upstream source had no declared SPDX license at the pinned revision. Do not copy or redistribute scripts, binaries or catalogue contents until licensing is clarified.
- Package availability does not imply device compatibility.
