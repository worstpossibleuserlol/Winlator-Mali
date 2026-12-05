# Ivanh00 / WinlatorMali-AdobeFix

- Repository: https://github.com/Ivanh00/WinlatorMali-AdobeFix
- Pinned branch: `adobefix-final`
- Pinned commit: `3544e2ee85cab16224656b937e4a9638ca74edb2`
- GitHub license metadata: MIT; the upstream repository's root `LICENSE` is retained in the submodule.
- Parent project: `GunaCharanTeja/WinlatorMali`.

## Useful changes documented upstream

- X-server drawable and pixmap handling changes, including row/stride and buffer handling used by the reported Adobe drawing issue.
- Additional validation around image and shared-memory drawing requests.
- A diagnostic window-dump tool and capture workflow on the development branch.
- The `aifix` compatibility shim and installer intended for Adobe Illustrator CC 2015.
- The `adobefix-final` branch documents Photoshop CC 2015 and Illustrator CC 2015 support in its tested setup and adds a stable-signing/release workflow.

## Branch selection

`adobefix-final` was chosen rather than the default `bionic-mali-1.2` branch because the upstream documentation describes it as the final one-click Illustrator-fix variant. It is an isolated full-source reference, not a cherry-pick into the Winlator Mali app.

## Compatibility limits

The upstream guide documents tests on a Samsung Galaxy Tab S11 Ultra / MediaTek Mali setup. That does not establish support on all Mali GPUs. The Infinix Note Edge (Dimensity 7100, Mali-G610 MC2, Android 16) remains untested by this project. No Adobe-specific patch is enabled or copied into the app by this reference branch.

## Licensing and reuse

The upstream root reports MIT and includes its own `LICENSE`. It inherits third-party components and their notices; preserve those notices and review file-level licenses before copying code. The submodule is pinned for review and attribution, not treated as blanket permission to relicense dependencies.

## Verification

Verified upstream branch and commit pins and inspected the upstream branch comparison. The code has not been merged into the core app, built as an APK, or tested on an Android device in this integration.
