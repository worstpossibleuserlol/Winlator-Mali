#!/usr/bin/env python3
"""Prepare the pinned upstream app source as Winlator Mali 1.0.0 Pre-Alpha."""
from __future__ import annotations
import json
import shutil
from pathlib import Path

from brand_literals import apply_branding, audit_branding


def replace_exactly(content: str, old: str, new: str, expected: int, label: str) -> str:
    count = content.count(old)
    if count != expected:
        raise SystemExit(f"expected {expected} {label!r} occurrence(s), found {count}")
    return content.replace(old, new)


def patch_file(app_root: Path, relative: str, patches: list[tuple[str, str, int, str]]) -> None:
    path = app_root / "app" / "src" / "main" / relative
    if not path.is_file():
        raise SystemExit(f"required UI file is missing: {path}")
    content = path.read_text(encoding="utf-8")
    for before, after, count, label in patches:
        content = replace_exactly(content, before, after, count, f"{relative}: {label}")
    path.write_text(content, encoding="utf-8")




def patch_bundled_proton(app_root: Path, source_root: Path) -> None:
    """Bundle and install Valve Proton 11 ARM64EC as the first ARM64EC container default."""
    manifest_path = source_root / "ci" / "proton-default.json"
    metadata = json.loads(manifest_path.read_text(encoding="utf-8"))
    expected = {
        "asset": "proton-11.0-2-arm64ec.wcp",
        "profileVersionName": "11.0-2-arm64ec",
        "versionCode": 19,
        "sha256": "a3f1d5373dc6870b8701e91543f4f404b2e0307ee3fe11beaa2ba12182dfe9c4",
    }
    for key, value in expected.items():
        if metadata.get(key) != value:
            raise SystemExit(f"bundled Proton manifest mismatch for {key}: {metadata.get(key)!r}")

    helper_path = app_root / "app" / "src" / "main" / "java" / "com" / "winlator" / "star" / "core" / "BundledProtonInstaller.kt"
    helper_path.parent.mkdir(parents=True, exist_ok=True)
    helper_path.write_text(r'''package com.winlator.star.core

import android.content.Context
import android.net.Uri
import android.util.Log
import com.winlator.star.contents.ContentProfile
import com.winlator.star.contents.ContentsManager
import java.io.File

/**
 * Installs the Proton 11 ARM64EC WCP shipped in this APK.
 *
 * The package is imported through ContentsManager so its profile and file targets receive the
 * same validation as a user-installed WCP. The default is written once: later launches do not
 * overwrite a default the user deliberately changed.
 */
object BundledProtonInstaller {
    private const val TAG = "BundledProton"
    private const val ASSET_PATH = "proton-default/proton-11.0-2-arm64ec.wcp"
    private const val VERSION_NAME = "11.0-2-arm64ec"
    private const val VERSION_CODE = 19
    private const val PREFS = "winlator_mali_bundled_runtime"
    private const val DEFAULT_SET_KEY = "proton_11_arm64ec_default_set"

    @JvmStatic
    @Synchronized
    fun installIfMissing(context: Context): Boolean {
        val app = context.applicationContext
        val contents = ContentsManager(app)
        contents.syncContents()

        var installed = findInstalled(contents)
        if (installed != null) {
            setDefaultOnce(app, installed)
            return true
        }

        val archive = File(app.cacheDir, "proton-11.0-2-arm64ec.wcp")
        try {
            app.assets.open(ASSET_PATH).use { input ->
                archive.outputStream().use { output -> input.copyTo(output) }
            }

            var phase = 0
            var installedAfter: ContentProfile? = null
            var failure: String? = null

            contents.extraContentFile(
                Uri.fromFile(archive),
                archive.length(),
                null,
                object : ContentsManager.OnInstallFinishedCallback {
                    override fun onFailed(reason: ContentsManager.InstallFailedReason, e: Exception?) {
                        contents.syncContents()
                        installedAfter = findInstalled(contents)
                        if (installedAfter == null) {
                            failure = "WCP import failed: $reason"
                            Log.e(TAG, failure ?: "WCP import failed", e)
                        }
                    }

                    override fun onSucceed(profile: ContentProfile) {
                        if (phase == 0) {
                            val version = profile.verName.orEmpty()
                                .replaceFirst(Regex("^proton-", RegexOption.IGNORE_CASE), "")
                                .lowercase()
                            if (profile.type != ContentProfile.ContentType.CONTENT_TYPE_PROTON ||
                                version != VERSION_NAME || profile.verCode != VERSION_CODE
                            ) {
                                phase = -1
                                failure = "Bundled WCP profile did not match Proton 11.0-2 ARM64EC v19"
                                Log.e(TAG, failure ?: "Bundled WCP profile mismatch")
                                return
                            }
                            phase = 1
                            contents.finishInstallContent(profile, this)
                        } else if (phase == 1) {
                            contents.syncContents()
                            installedAfter = findInstalled(contents)
                        }
                    }
                },
            )

            installed = installedAfter ?: findInstalled(contents)
            if (installed == null) {
                Log.e(TAG, failure ?: "Proton 11.0-2 ARM64EC was not present after import")
                return false
            }
            setDefaultOnce(app, installed)
            Log.i(TAG, "Proton 11.0-2 ARM64EC installed and available")
            return true
        } catch (e: Exception) {
            Log.e(TAG, "Could not install the bundled Proton 11 ARM64EC runtime", e)
            return false
        } finally {
            archive.delete()
        }
    }

    private fun findInstalled(contents: ContentsManager): ContentProfile? =
        contents.getProfiles(ContentProfile.ContentType.CONTENT_TYPE_PROTON).orEmpty()
            .firstOrNull {
                it.remoteUrl.isNullOrEmpty() &&
                    it.verName.orEmpty().replaceFirst(Regex("^proton-", RegexOption.IGNORE_CASE), "")
                        .equals(VERSION_NAME, ignoreCase = true) &&
                    it.verCode == VERSION_CODE
            }

    private fun setDefaultOnce(context: Context, profile: ContentProfile) {
        val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        if (prefs.getBoolean(DEFAULT_SET_KEY, false)) return
        NewContainerDefaults.setLayer(
            context,
            NewContainerDefaults.ARCH_ARM64EC,
            ContentsManager.getEntryName(profile),
        )
        prefs.edit().putBoolean(DEFAULT_SET_KEY, true).apply()
    }
}
''', encoding="utf-8")

    splash_path = app_root / "app" / "src" / "main" / "java" / "com" / "winlator" / "star" / "ui" / "screens" / "SplashViewModel.kt"
    if not splash_path.is_file():
        raise SystemExit(f"required startup file is missing: {splash_path}")
    splash = splash_path.read_text(encoding="utf-8")
    splash = replace_exactly(
        splash,
        "import com.winlator.star.xenvironment.ImageFsInstaller\n",
        "import com.winlator.star.xenvironment.ImageFsInstaller\nimport com.winlator.star.core.BundledProtonInstaller\n",
        1,
        "SplashViewModel Proton installer import",
    )
    splash = replace_exactly(
        splash,
        "import kotlinx.coroutines.launch\n",
        "import kotlinx.coroutines.launch\nimport kotlinx.coroutines.withContext\n",
        1,
        "SplashViewModel withContext import",
    )
    splash = replace_exactly(
        splash,
        "ImageFsInstaller.stageBundledComponents(getApplication(), imageFs)",
        "ImageFsInstaller.stageBundledComponents(getApplication(), imageFs)\n                BundledProtonInstaller.installIfMissing(getApplication())",
        1,
        "install bundled Proton on an existing imagefs",
    )
    splash = replace_exactly(
        splash,
        "                _progress.value = 100\n                _showProceed.value = true",
        "                viewModelScope.launch(Dispatchers.IO) {\n"
        "                    BundledProtonInstaller.installIfMissing(getApplication())\n"
        "                    withContext(Dispatchers.Main) {\n"
        "                        _progress.value = 100\n"
        "                        _showProceed.value = true\n"
        "                    }\n"
        "                }",
        1,
        "finish first-run setup only after bundled Proton import",
    )
    splash_path.write_text(splash, encoding="utf-8")

    deck_path = app_root / "app" / "src" / "main" / "java" / "com" / "winlator" / "star" / "ui" / "deck" / "DeckFirstContainer.kt"
    deck = deck_path.read_text(encoding="utf-8")
    old_load = '''                val json = withContext(Dispatchers.IO) { Downloader.downloadString(ContentsManager.REMOTE_PROFILES) }
                    ?: throw IllegalStateException("No connection")
                val rows = withContext(Dispatchers.Default) { parseCatalog(json) }
                fun of(t: ContentProfile.ContentType) = rows.filter { it.type == t }
                fun choices(list: List<ContentProfile>) = list.map { FcChoice(it.verName, profile = it) }

                val protons = choices(of(ContentProfile.ContentType.CONTENT_TYPE_PROTON))
                proton.fill(protons, protons.filter { it.label.startsWith("DroidDeck-Proton", true) && it.label.contains("arm64ec", true) }
                    .maxWithOrNull(compareBy<FcChoice> { it.profile!!.verCode }.then(BY_NAME))
                    ?: protons.filter { it.label.contains("arm64ec", true) }.maxWithOrNull(BY_NAME))'''
    new_load = '''                // Complete the local bundled-runtime import before reading installed profiles.
                // This also closes the race with the asynchronous splash-time installer.
                withContext(Dispatchers.IO) {
                    com.winlator.star.core.BundledProtonInstaller.installIfMissing(app)
                }
                val localRows = withContext(Dispatchers.IO) {
                    val manager = ContentsManager(app).apply { syncContents() }
                    ContentProfile.ContentType.values()
                        .flatMap { manager.getProfiles(it).orEmpty() }
                        .filter { it.remoteUrl.isNullOrEmpty() }
                }
                val catalogJson = withContext(Dispatchers.IO) {
                    runCatching { Downloader.downloadString(ContentsManager.REMOTE_PROFILES) }.getOrNull()
                }
                val remoteRows = catalogJson?.let { source ->
                    withContext(Dispatchers.Default) {
                        runCatching { parseCatalog(source) }.getOrElse { emptyList() }
                    }
                }.orEmpty()
                // Prefer installed files over matching online rows: the wizard remains usable offline.
                val rows = (localRows + remoteRows).distinctBy { ContentsManager.getEntryName(it) }
                fun of(t: ContentProfile.ContentType) = rows.filter { it.type == t }
                fun choices(list: List<ContentProfile>) = list.map { FcChoice(it.verName, profile = it) }

                val protons = choices(of(ContentProfile.ContentType.CONTENT_TYPE_PROTON))
                if (protons.isEmpty()) {
                    throw IllegalStateException(
                        "No Proton runtime is available. Connect to the internet or reinstall Winlator Mali to restore the bundled runtime."
                    )
                }
                val bundledValve = protons.firstOrNull { choice ->
                    val profile = choice.profile
                    profile != null && profile.remoteUrl.isNullOrEmpty() && profile.verCode == 19 &&
                        profile.verName.orEmpty()
                            .replaceFirst(Regex("^proton-", RegexOption.IGNORE_CASE), "")
                            .equals("11.0-2-arm64ec", ignoreCase = true)
                }
                proton.fill(protons, bundledValve ?: (protons.filter { it.label.startsWith("DroidDeck-Proton", true) && it.label.contains("arm64ec", true) }
                    .maxWithOrNull(compareBy<FcChoice> { it.profile!!.verCode }.then(BY_NAME))
                    ?: protons.filter { it.label.contains("arm64ec", true) }.maxWithOrNull(BY_NAME)))'''
    deck = replace_exactly(deck, old_load, new_load, 1, "offline-first first-container catalog")

    old_merged = '''                fun merged(t: ContentProfile.ContentType): List<ContentProfile> {
                    val seen = HashSet<String>()
                    return (of(t) + nightly.filter { it.type == t }).filter { it.remoteUrl.orEmpty().endsWith(".wcp", true) && seen.add(it.remoteUrl!!) }
                }'''
    new_merged = '''                fun merged(t: ContentProfile.ContentType): List<ContentProfile> {
                    val installed = localRows.filter { it.type == t }
                    val catalog = of(t).filter { it.remoteUrl.orEmpty().endsWith(".wcp", true) }
                    return (installed + catalog + nightly.filter { it.type == t })
                        .distinctBy { ContentsManager.getEntryName(it) }
                }'''
    deck = replace_exactly(deck, old_merged, new_merged, 1, "include installed layers in offline component pickers")

    old_install = '''    /** Downloads and installs one catalog row (or finds it installed) and returns the installed profile. */
    private suspend fun install(row: ContentProfile, label: String): ContentProfile {
        val type = row.type
        val before = withContext(Dispatchers.IO) { installed(type).map { ContentsManager.getEntryName(it) }.toSet() }'''
    new_install = '''    private fun normalizedInstallVersion(type: ContentProfile.ContentType, value: String): String =
        if (type == ContentProfile.ContentType.CONTENT_TYPE_PROTON) {
            value.replaceFirst(Regex("^proton-", RegexOption.IGNORE_CASE), "")
        } else value

    /** Downloads and installs one catalog row (or finds it installed) and returns the installed profile. */
    private suspend fun install(row: ContentProfile, label: String): ContentProfile {
        val type = row.type
        val requestedVersions = listOfNotNull(row.versionName, row.verName)
            .map { normalizedInstallVersion(type, it) }.toSet()
        val alreadyInstalled = withContext(Dispatchers.IO) {
            installed(type).firstOrNull { profile ->
                profile.verCode == row.verCode &&
                    listOfNotNull(profile.versionName, profile.verName)
                        .any { normalizedInstallVersion(type, it) in requestedVersions }
            }
        }
        if (alreadyInstalled != null) return alreadyInstalled

        val before = withContext(Dispatchers.IO) { installed(type).map { ContentsManager.getEntryName(it) }.toSet() }'''
    deck = replace_exactly(deck, old_install, new_install, 1, "reuse installed runtime layers before downloading")

    old_after = '''        return after.firstOrNull { ContentsManager.getEntryName(it) !in before }
            ?: after.firstOrNull { it.verName.equals(row.versionName ?: row.verName, true) && it.verCode == row.verCode }
            ?: after.firstOrNull { row.verName.contains(it.verName, true) && it.verCode == row.verCode }
            ?: throw IllegalStateException("$label wasn't found after installing")'''
    new_after = '''        return after.firstOrNull { ContentsManager.getEntryName(it) !in before }
            ?: after.firstOrNull { profile ->
                profile.verCode == row.verCode &&
                    listOfNotNull(profile.versionName, profile.verName)
                        .any { normalizedInstallVersion(type, it) in requestedVersions }
            }
            ?: throw IllegalStateException("$label wasn't found after installing")'''
    deck = replace_exactly(deck, old_after, new_after, 1, "use normalized version identity after installation")

    old_wizard = '''        DeckRowDivider()
        PickField(fc.backend, !locked)
    }
    Spacer(Modifier.height(18.dp))
    DeckCard {
        PickField(fc.proton, !locked)'''
    new_wizard = '''        DeckRowDivider()
        PickField(fc.backend, !locked)
        if (fc.gpuLabel?.contains("Mali", ignoreCase = true) == true) {
            DeckRowDivider()
            DeckRow(
                title = "Mali GPU detected",
                subtitle = "Keep the phone's OEM graphics driver. Turnip drivers target Adreno; Vulkan and DXVK support must be confirmed on this device.",
            )
        }
    }
    Spacer(Modifier.height(18.dp))
    DeckCard {
        PickField(fc.proton, !locked)'''
    deck = replace_exactly(deck, old_wizard, new_wizard, 1, "show Mali-specific guidance in first-container setup")

    old_picker = '''                val protons = choices(of(ContentProfile.ContentType.CONTENT_TYPE_PROTON))
                proton.fill(protons, protons.filter { it.label.startsWith("DroidDeck-Proton", true) && it.label.contains("arm64ec", true) }
                    .maxWithOrNull(compareBy<FcChoice> { it.profile!!.verCode }.then(BY_NAME))
                    ?: protons.filter { it.label.contains("arm64ec", true) }.maxWithOrNull(BY_NAME))
'''
    new_picker = '''                val protons = choices(of(ContentProfile.ContentType.CONTENT_TYPE_PROTON))
                val bundledValve = protons.firstOrNull { choice ->
                    val profile = choice.profile
                    profile != null && profile.verCode == 19 &&
                        profile.versionName.equals("11.0-2-arm64ec", ignoreCase = true)
                }
                proton.fill(protons, bundledValve ?: (protons.filter { it.label.startsWith("DroidDeck-Proton", true) && it.label.contains("arm64ec", true) }
                    .maxWithOrNull(compareBy<FcChoice> { it.profile!!.verCode }.then(BY_NAME))
                    ?: protons.filter { it.label.contains("arm64ec", true) }.maxWithOrNull(BY_NAME)))
'''
    deck = replace_exactly(deck, old_picker, new_picker, 1, "first-container bundled Proton default")
    old_install = '''        val type = row.type
        val before = withContext(Dispatchers.IO) { installed(type).map { ContentsManager.getEntryName(it) }.toSet() }
'''
    new_install = '''        val type = row.type
        val requestedVersion = row.versionName ?: row.verName
        val alreadyInstalled = withContext(Dispatchers.IO) {
            installed(type).firstOrNull {
                it.verCode == row.verCode && it.verName.equals(requestedVersion, ignoreCase = true)
            }
        }
        if (alreadyInstalled != null) return alreadyInstalled

        val before = withContext(Dispatchers.IO) { installed(type).map { ContentsManager.getEntryName(it) }.toSet() }
'''
    deck = replace_exactly(deck, old_install, new_install, 1, "reuse preinstalled Proton in Deck first-container flow")
    deck_path.write_text(deck, encoding="utf-8")

    gpu_info_path = app_root / "app" / "src" / "main" / "java" / "com" / "winlator" / "star" / "deviceinfo" / "GpuInfo.kt"
    if not gpu_info_path.is_file():
        raise SystemExit(f"required GPU detection file is missing: {gpu_info_path}")
    gpu_info = gpu_info_path.read_text(encoding="utf-8")
    gpu_info = replace_exactly(
        gpu_info,
        'val mali = if (adreno || !File("/dev/mali0").exists()) null else maliName(vulkanName)',
        'val mali = if (adreno) null else maliName(vulkanName)',
        1,
        "detect Mali without requiring /dev/mali0 to be app-readable",
    )
    gpu_info_path.write_text(gpu_info, encoding="utf-8")

    device_info_path = app_root / "app" / "src" / "main" / "java" / "com" / "winlator" / "star" / "deviceinfo" / "DeviceInfo.kt"
    if not device_info_path.is_file():
        raise SystemExit(f"required device diagnostics file is missing: {device_info_path}")
    device_info = device_info_path.read_text(encoding="utf-8")
    device_info = replace_exactly(
        device_info,
        '        add("Family", gpu.family)\\n',
        '        add("Family", gpu.family)\\n'
        '        if (gpu.family.equals("Mali", ignoreCase = true)) {\\n'
        '            add("Driver baseline", "OEM/system Android graphics driver")\\n'
        '            add("Turnip", "Adreno-only; it is not a Mali driver")\\n'
        '            add("Custom driver policy", "No experimental Mali driver is enabled automatically")\\n'
        '        }\\n',
        1,
        "add Mali driver guidance to copied device diagnostics",
    )
    device_info_path.write_text(device_info, encoding="utf-8")


def main() -> None:
    source_root = Path(__file__).resolve().parents[1]
    app_root = Path.cwd()
    gradle_file = app_root / "app" / "build.gradle"
    strings_file = app_root / "app" / "src" / "main" / "res" / "values" / "strings.xml"
    if not gradle_file.is_file() or not strings_file.is_file():
        raise SystemExit("run this script from the checked-out app source root")

    gradle = gradle_file.read_text(encoding="utf-8")
    gradle = replace_exactly(gradle, "versionCode 111", "versionCode 1001", 1, "versionCode")
    gradle = replace_exactly(gradle, 'versionName "3.3.1"', 'versionName "1.0.1 Pre-Alpha"', 1, "versionName")
    gradle = replace_exactly(gradle, 'applicationId "com.winlator.banner"', 'applicationId "com.winlator.mali"', 1, "standard applicationId")
    gradle = replace_exactly(gradle, 'resValue "string", "app_name", "Bannerlator Bionic"', 'resValue "string", "app_name", "Winlator Mali"', 1, "standard app label")
    gradle_file.write_text(gradle, encoding="utf-8")

    strings = strings_file.read_text(encoding="utf-8")
    strings = replace_exactly(strings, '<string name="app_name">Bannerlator Bionic</string>', '<string name="app_name">Winlator Mali</string>', 1, "main app label")
    strings = replace_exactly(
        strings,
        "Makes the GPU report itself to the game as a Steam Deck, which can unlock better graphics settings or code paths in some games. Only works on Bannerlator\\'s own (Banners-Turnip) drivers — ignored on stock Turnip.",
        "Makes the GPU report itself to the game as a Steam Deck, which can unlock better graphics settings or code paths in some games. It applies only to the supported Banners-Turnip driver stack; it does not enable a Mali driver feature.",
        1,
        "Adreno-only Steam Deck emulation explanation",
    )
    strings = replace_exactly(strings, "https://github.com/The412Banner/Bannerlator/releases", "https://github.com/worstpossibleuserlol/Winlator-Mali/releases", 1, "in-app release link")
    if "Bannerlator" not in strings:
        raise SystemExit("expected upstream app branding in strings.xml")
    strings_file.write_text(strings.replace("Bannerlator", "Winlator Mali"), encoding="utf-8")

    resource_root = app_root / "app" / "src" / "main" / "res"
    lab_files = sorted(resource_root.glob("values*/strings_lab.xml"))
    if not lab_files:
        raise SystemExit("no localized strings_lab.xml resources were found")
    translated_files = translated_terms = 0
    for lab_file in lab_files:
        content = lab_file.read_text(encoding="utf-8")
        count = content.count("Bannerlator")
        if count:
            translated_files += 1
            translated_terms += count
            lab_file.write_text(content.replace("Bannerlator", "Winlator Mali"), encoding="utf-8")
    if translated_files == 0 or translated_terms < 5:
        raise SystemExit("localized app branding was not found; refusing a partial rebrand")

    patch_file(app_root, "java/com/winlator/star/ui/deck/DeckOnboarding.kt", [
        ('"Welcome to Bannerlator"', '"Welcome to Winlator Mali"', 1, "welcome heading"),
        ('"Set up Bannerlator"', '"Set up Winlator Mali"', 2, "setup headings"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/NeonArt.kt", [("Bannerlator", "Winlator Mali", 2, "logo wordmark")])
    patch_file(app_root, "java/com/winlator/star/ui/simple/LabFrame.kt", [('"Bannerlator"', '"Winlator Mali"', 2, "Lab header labels")])
    patch_file(app_root, "java/com/winlator/star/ui/simple/LabSettingsDialogs.kt", [
        ('Text("Bannerlator Bionic"', 'Text("Winlator Mali"', 1, "About title"),
        ('"The412Banner" to "Bannerlator",', '"The412Banner" to "The412Banner",', 1, "upstream contributor label"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/deck/settings/DeckAppSettings.kt", [('overline = "Bannerlator"', 'overline = "Winlator Mali"', 1, "Deck settings overline")])
    patch_file(app_root, "java/com/winlator/star/ui/deck/DeckShell.kt", [('?: "Bannerlator"', '?: "Winlator Mali"', 1, "Deck fallback title")])
    patch_file(app_root, "java/com/winlator/star/ui/simple/LabLaunchDialogs.kt", [("Bannerlator", "Winlator Mali", 2, "launch dialog copy")])

    glossary_path = app_root / "app" / "src" / "main" / "java" / "com" / "winlator" / "star" / "ui" / "components" / "GlossarySheet.kt"
    glossary = glossary_path.read_text(encoding="utf-8")
    glossary = replace_exactly(glossary,
        "The open-source Vulkan driver for Adreno GPUs that Bannerlator uses for best performance and compatibility.",
        "Turnip is an open-source Vulkan driver for Adreno GPUs. It is not a Mali driver; Winlator Mali keeps the OEM Mali driver as its default.",
        1, "Turnip glossary entry")
    glossary = replace_exactly(glossary,
        "A loader that lets Bannerlator use a custom GPU driver (like Turnip) instead of your phone's built-in one — usually for better speed and compatibility on Adreno.",
        "A loader for supported custom Android GPU drivers such as Turnip on Adreno devices. It does not make Turnip compatible with Mali GPUs.",
        1, "Adrenotools glossary entry")
    glossary = replace_exactly(glossary,
        "Makes the GPU report itself to the game as a Steam Deck, which can unlock better graphics settings or code paths in some games. Only works on Bannerlator's own (Banners-Turnip) drivers — ignored on stock Turnip.",
        "Makes the GPU report itself to the game as a Steam Deck, which can unlock better graphics settings or code paths in some games. It applies only to the supported Banners-Turnip driver stack; it does not enable a Mali driver feature.",
        1, "Steam Deck emulation glossary entry")
    glossary = replace_exactly(glossary, "Bannerlator", "Winlator Mali", 6, "remaining glossary brand labels")
    glossary_path.write_text(glossary, encoding="utf-8")

    patch_file(app_root, "java/com/winlator/star/ui/screens/PerfDisclaimerDialog.kt", [("Bannerlator", "Winlator Mali", 2, "performance disclaimer")])
    patch_file(app_root, "java/com/winlator/star/ui/simple/LabLogs.kt", [("Bannerlator", "Winlator Mali", 5, "Lab log descriptions")])
    patch_file(app_root, "java/com/winlator/star/ui/files/FmOps.kt", [
        ('Triple("Bannerlator", HomeIcons.folder, File(internal, "Bannerlator")),',
         'Triple("Winlator Mali", HomeIcons.folder, File(internal, "Bannerlator")),',
         1, "file-manager display label"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/screens/WineChannelInfo.kt", [("Bannerlator", "Winlator Mali", 3, "Wine channel explanations")])
    patch_file(app_root, "java/com/winlator/star/ui/XServerDrawer.kt", [("Bannerlator", "Winlator Mali", 2, "X server display copy")])
    patch_file(app_root, "java/com/winlator/star/ui/simple/LabAddGames.kt", [("Bannerlator", "Winlator Mali", 2, "Steam library description")])
    patch_file(app_root, "java/com/winlator/star/ui/AppDrawer.kt", [
        ("https://github.com/The412Banner/Bannerlator", "https://github.com/worstpossibleuserlol/Winlator-Mali", 2, "repository and issue links"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/simple/LabCommunityPages.kt", [('listOf("BANNERLATOR")', 'listOf("COMMUNITY")', 1, "community source badge")])
    patch_file(app_root, "java/com/winlator/star/ui/screens/LogManagerScreen.kt", [("Bannerlator", "Winlator Mali", 10, "log manager descriptions")])
    patch_file(app_root, "java/com/winlator/star/MainActivity.kt", [
        ('text = "Bannerlator Bionic"', 'text = "Winlator Mali"', 1, "splash/app title"),
        ('AboutRow("The412Banner",    "Bannerlator")', 'AboutRow("The412Banner",    "Winlator Mali")', 1, "About attribution label"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/deck/DeckInGame.kt", [
        ("The game closes and Bannerlator saves and syncs as usual.", "The game closes and Winlator Mali saves and syncs as usual.", 1, "Deck exit confirmation"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/deck/LabInGamePerf.kt", [
        ("Bannerlator asked for", "Winlator Mali asked for", 1, "refresh-rate explanation"),
        ('"Classic Bannerlator overlay."', '"Classic Winlator Mali overlay."', 1, "classic overlay description"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/screens/XmbAddGameDialogs.kt", [
        ("Bannerlator's Steam store", "Winlator Mali's Steam library", 2, "XMB Steam library copy"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/screens/GameActionsHost.kt", [
        ("Bannerlator's Steam store", "Winlator Mali's Steam library", 2, "game action library copy"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/simple/SimpleLayouts.kt", [
        ('Text("Bannerlator"', 'Text("Winlator Mali"', 1, "Simple layout header"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/simple/LabContents.kt", [
        ('Downloads › bannerlator (default)', 'Downloads › Winlator Mali (legacy folder)', 1, "save-folder label"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/simple/LabContentsLinux.kt", [
        ("Bannerlator Proton (ARM64)", "Winlator Mali Proton (ARM64)", 1, "Proton list label"),
    ])
    patch_file(app_root, "java/com/winlator/star/ui/screens/XmbGameTools.kt", [
        ("in Download/Bannerlator/game saves yet.", "in Winlator Mali's legacy game-saves folder yet.", 1, "backup empty-state label"),
    ])

    # Rebrand UI string literals only. Never rename Kotlin/Java identifiers, comments,
    # URLs, or legacy storage paths: those are API/storage compatibility surfaces.
    ui_root = app_root / "app" / "src" / "main" / "java" / "com" / "winlator" / "star" / "ui"
    if not ui_root.is_dir():
        raise SystemExit(f"Android UI source directory is missing: {ui_root}")
    changed_ui_files, changed_ui_terms = apply_branding([ui_root])
    preserved_path_file = ui_root / "files" / "FmOps.kt"
    fm_ops = preserved_path_file.read_text(encoding="utf-8")
    expected_fm = 'Triple("Winlator Mali", HomeIcons.folder, File(internal, "Bannerlator"))'
    if fm_ops.count(expected_fm) != 1:
        raise SystemExit("legacy file-manager folder path or display label changed unexpectedly")
    remaining_ui = audit_branding([ui_root, app_root / "app" / "src" / "main" / "java" / "com" / "winlator" / "star" / "MainActivity.kt"])
    if remaining_ui:
        raise SystemExit("visible UI branding remains: " + "; ".join(remaining_ui))

    # Keep legacy internal folder names, service IDs and upstream source attribution unchanged.
    icon_root = source_root / "branding" / "winlator-icon" / "app" / "src" / "main" / "res"
    app_res = app_root / "app" / "src" / "main" / "res"
    if not icon_root.is_dir():
        raise SystemExit(f"original Winlator icon source is missing: {icon_root}")
    copied = 0
    for src in icon_root.rglob("*"):
        if src.is_file():
            dst = app_res / src.relative_to(icon_root)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied += 1
    expected_icon = app_res / "mipmap-xxxhdpi" / "ic_launcher.png"
    if copied != 18 or not expected_icon.is_file():
        raise SystemExit(f"launcher icon copy incomplete: copied {copied} files")

    patch_bundled_proton(app_root, source_root)

    print("Prepared Winlator Mali 1.0.1 Pre-Alpha")
    print("  applicationId: com.winlator.mali")
    print("  app label: Winlator Mali")
    print("  versionCode: 1001")
    print("  versionName: 1.0.1 Pre-Alpha")
    print(f"  original Winlator launcher resources copied: {copied}")
    print(f"  localized resource files rebranded: {translated_files} ({translated_terms} text matches)")
    print(f"  additional UI files rebranded: {changed_ui_files} ({changed_ui_terms} text matches)")
    print("  visible UI branding audit: passed (legacy storage path preserved)")
    print("  visible UI headings, help text, and app links rebranded")


if __name__ == "__main__":
    main()
