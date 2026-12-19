# Visual mod-menu overlay

The injected menu adds an in-app Android overlay to the Unity activity. Its two toggles are purely visual: a centered crosshair and a translucent screen dimmer. It does not patch IL2CPP, read or write game memory, or change gameplay state.

## Build

Run **Build visual mod-menu APK** from the repository's Actions tab, or push changes to the active build branch. The workflow downloads `default.apk` from the repository's `rawapk` release, decodes code with apktool without rebuilding Android resources, patches `UnityPlayerActivity`, assembles the overlay Smali into the primary DEX, replaces only `classes.dex` while preserving the original app resources, signs the APK, then publishes `visual-mod-menu-apk` as a seven-day artifact.

For a stable signing identity, configure all four repository Actions secrets: `MOD_KEYSTORE_BASE64`, `MOD_KEY_ALIAS`, `MOD_STORE_PASSWORD`, and `MOD_KEY_PASSWORD`. If none are configured, the workflow uses a temporary debug key. That APK is installable as a fresh app but cannot update the original installation or a later build signed with a different temporary key; uninstall the original before installing it.

The patcher fails closed if the expected Unity activity or lifecycle methods are missing, if a partial patch is found, or if the target Smali package already exists. The input APK is kept out of Git and only downloaded into the runner's temporary directory.
