# The412Banner / Bannerlator

- Repository: https://github.com/The412Banner/Bannerlator
- Pinned ref: `main`
- Pinned commit: `8b118469563c46304eb23f6015e311d906aa3604`
- License: GPL-3.0; retain its license and third-party notices.
- Project lineage: Winlator → cmod → Bionic Nightly → Star Bionic → Bannerlator.

## Selected UI and useful features

The `ui/bannerlator` branch selects Bannerlator's existing app source, including:

- Lab home and library surfaces.
- Deck-style home, library and settings.
- XMB-style navigation and controller focus handling.
- In-game settings, controller and performance panels.
- Community game configuration and Mali issue-reporting workflows.

The app uses Jetpack Compose and Material 3. Its UI is coupled to the matching navigation, resources, state and app dependencies.

## Integration boundary

On `ui/bannerlator`, the `app` submodule is redirected to the complete Bannerlator repository at the pinned commit. This is intentionally an isolated full-app variant, not a claim that individual Compose files have been ported into the older Java app. The branch index documents the upstream package/application ID and build caveats.

The standard Bannerlator flavor still uses application ID `com.winlator.banner` and label `Bannerlator Bionic`; Winlator Mali rebranding and APK validation have not yet been done. No Mali-G610 compatibility claim is made for the Infinix Note Edge. Preserve GPL-3.0 and nested third-party notices in any later derived build.
