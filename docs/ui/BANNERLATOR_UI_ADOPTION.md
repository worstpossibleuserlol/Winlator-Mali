# Winlator Mali UI adoption branch

## Selection

- Selected source: [The412Banner/Bannerlator](https://github.com/The412Banner/Bannerlator)
- Selected ref: `main`
- Pinned commit: `8b118469563c46304eb23f6015e311d906aa3604`
- License: GPL-3.0
- Branch in this repository: `ui/bannerlator`

## What was added

The `app` Git submodule points to the complete Winlator Mali repository at the pinned commit. This preserves the matching Compose navigation, UI state, assets, theme code, and app-side dependencies instead of copying isolated Kotlin files into the older Winlator Java app.

The UI family selected from Winlator Mali includes:

- **Lab:** a tile-based home and library experience, with game tiles and Lab navigation.
- **Deck:** a controller-friendly shell and game library with several browsing modes.
- **XMB:** console-style navigation, game rows, focus handling, and controller navigation.
- **Settings surfaces:** Deck-style settings pages and graphics/performance sections.
- **In-game surfaces:** controller, performance, and menu overlays supplied by the upstream app.

The project uses Jetpack Compose and Material 3. These are the upstream UI surfaces, not newly invented mock screens.

## Why the complete app source is pinned

The original legacy app submodule uses the older `com.winlator` Java app structure. The selected upstream UI is implemented in its own `com.winlator.star` application, with Compose navigation, state models, resources, and dependencies. Copying only `DeckHome.kt`, `DeckShell.kt`, or `LabHome.kt` would leave missing symbols and supporting code, and would not produce a working UI.

For that reason, this branch changes only its own `app` submodule URL and gitlink to the Winlator Mali source. Other branches and `main` are unaffected.

## Identity and build caveats

The pinned upstream app currently declares:

- Gradle namespace: `com.winlator.star`
- Standard flavor application ID: `com.winlator.banner`
- Standard flavor label before release preparation: `Winlator Mali`
- Launcher icon: original Winlator launcher resources applied during release preparation

Release preparation changes the standard flavor application ID to `com.winlator.mali`, label to `Winlator Mali`, version to `1.0.0 Pre-Alpha`, and applies visible UI branding. The Gradle namespace remains `com.winlator.star` so manifest/class references remain consistent; internal storage paths and service IDs retain their legacy values.

Winlator Mali's native build setup differs from the older Winlator app module. The surrounding root `vortek` and `gladio` submodules are retained for reference, but their compatibility with this app variant has not been validated.

## Device compatibility

The upstream repository states that it is a personal build and does not guarantee operation on other hardware. The Infinix Note Edge (Dimensity 7100 / Mali-G610 MC2 / Android 16) has not been tested by this integration. No custom Mali driver is selected or enabled by this branch.

## License and attribution

The app submodule retains Winlator Mali's GPL-3.0 `LICENSE` and third-party notices. Keep those notices with the source and any derived distribution. Other repository components retain their own licenses.

## Verification

Verified:
- Winlator Mali main ref resolves to the pinned commit.
- The branch records the complete app project as a Git submodule.
- The parent branch is a new branch based on `integration/all-selected-forks`.

Not performed:
- APK/Gradle/NDK build.
- Installation or UI runtime test.
- Testing on Mali-G610 or the Infinix Note Edge.
- Rebranding of package name, application label, or icon.
