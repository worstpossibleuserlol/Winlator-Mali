# Original Winlator launcher icon

The release build restores the original Winlator launcher resources from:

- Repository: https://github.com/brunodev85/winlator-app
- Pinned source commit: `a030f552f452158a2db64fdb32b490fa19c0b48d`
- Source paths: `app/src/main/res/mipmap-*`, `mipmap-anydpi-v26`, and `values/ic_launcher_background.xml`

The resource files are stored under `branding/winlator-icon/` and copied into the pinned app source by `scripts/prepare_prealpha.py`. The launcher icon is not generated or modified by this release step. Retain the upstream source and license notices.
