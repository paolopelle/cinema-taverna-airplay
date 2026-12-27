# SPDX-License-Identifier: GPL-3.0-only
# Apply to Android AirPlay Server v0.0.36 (jqssun/android-airplay-server).
from pathlib import Path
activity = Path("app/src/main/kotlin/io/github/jqssun/airplay/MainActivity.kt")
text = activity.read_text()
marker = "// Cinema Taverna: auto-dismiss after the last sender disconnects."
if marker not in text:
    anchor = "        // auto-enter pre-declared in pip params"
    assert text.count(anchor) == 1, "Source mismatch"
    block = """        // Cinema Taverna: auto-dismiss after the last sender disconnects.
        // Leave the foreground receiver service running for the next session.
        lifecycleScope.launch {
            repeatOnLifecycle(Lifecycle.State.STARTED) {
                var hadConnection = false
                viewModel.connectionCount.collectLatest { count ->
                    if (count > 0) {
                        hadConnection = true
                    } else if (hadConnection &&
                        viewModel.pref(Prefs.RUN_IN_BACKGROUND).value) {
                        delay(1500)
                        if (viewModel.connectionCount.value == 0) finish()
                    }
                }
            }
        }

"""
    text = text.replace(anchor, block + anchor, 1)
    assert text.count("import kotlinx.coroutines.flow.combine") == 1
    text = text.replace("import kotlinx.coroutines.flow.combine", "import kotlinx.coroutines.flow.combine\nimport kotlinx.coroutines.flow.collectLatest", 1)
    activity.write_text(text)
gradle=Path("app/build.gradle.kts")
text=gradle.read_text()
original='applicationId = "io.github.jqssun.airplay"'
custom='applicationId = "io.github.jqssun.airplay.cinemataverna"'
if custom not in text:
    assert text.count(original)==1, "Unexpected applicationId"
    gradle.write_text(text.replace(original,custom,1))
# Button on the projector: open the precise Android system control for EAirPlay.
settings=Path("app/src/main/kotlin/io/github/jqssun/airplay/ui/SettingsScreen.kt")
text=settings.read_text()
marker="// Cinema Taverna: manage the BenQ receiver on the projector."
if marker not in text:
    anchor='        SectionHeader(stringResource(R.string.section_server))'
    assert text.count(anchor)==1, "Settings UI source mismatch"
    block="""        // Cinema Taverna: manage the BenQ receiver on the projector.
        val benqContext = LocalContext.current
        val benqLifecycle = LocalLifecycleOwner.current
        val benqPackage = "com.ecloud.eairplay"
        fun benqEnabled(): Boolean? = runCatching {
            benqContext.packageManager.getApplicationInfo(
                benqPackage, android.content.pm.PackageManager.MATCH_DISABLED_COMPONENTS
            ).enabled
        }.getOrNull()
        var benqActive by remember { mutableStateOf(benqEnabled()) }
        DisposableEffect(benqLifecycle) {
            val observer = LifecycleEventObserver { _, event ->
                if (event == Lifecycle.Event.ON_RESUME) benqActive = benqEnabled()
            }
            benqLifecycle.lifecycle.addObserver(observer)
            onDispose { benqLifecycle.lifecycle.removeObserver(observer) }
        }
        SectionHeader("Ricevitore originale BenQ")
        ListItem(
            headlineContent = { Text("AirPlay originale") },
            supportingContent = {
                Text(when (benqActive) {
                    true -> "Attivo · gestisci da Android TV"
                    false -> "Disattivato · Cinema Taverna resta indipendente"
                    null -> "Stato non disponibile · apri le impostazioni"
                })
            },
            trailingContent = {
                Button(
                    modifier = Modifier.dpadFocus(),
                    onClick = {
                        val intent = Intent(
                            Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                            Uri.parse("package:$benqPackage")
                        )
                        try {
                            benqContext.startActivity(intent)
                        } catch (_: ActivityNotFoundException) {
                            try {
                                benqContext.startActivity(Intent(Settings.ACTION_MANAGE_APPLICATIONS_SETTINGS))
                            } catch (_: ActivityNotFoundException) {
                                android.widget.Toast.makeText(benqContext, "Apri Impostazioni > App", android.widget.Toast.LENGTH_LONG).show()
                            }
                        }
                    }
                ) { Text(if (benqActive == true) "Disattiva" else if (benqActive == false) "Attiva" else "Gestisci") }
            }
        )

"""
    settings.write_text(text.replace(anchor,block+anchor,1))
manifest=Path("app/src/main/AndroidManifest.xml")
text=manifest.read_text()
query='    <queries>\n        <package android:name="com.ecloud.eairplay" />\n    </queries>\n\n'
if 'android:name="com.ecloud.eairplay"' not in text:
    assert text.count("    <application")==1
    manifest.write_text(text.replace("    <application",query+"    <application",1))
prefs=Path("app/src/main/kotlin/io/github/jqssun/airplay/Prefs.kt")
text=prefs.read_text()
for old,new in [
    ('str("server_name", "Android AirPlay", restart = true)', 'str("server_name", "Cinema Taverna", restart = true)'),
    ('str("resolution", AUTO, restart = true)', 'str("resolution", "3840x2160", restart = true)'),
]:
    if new not in text:
        assert text.count(old)==1, "Preferences source mismatch"
        text=text.replace(old,new,1)
prefs.write_text(text)
strings=Path("app/src/main/res/values/strings.xml")
text=strings.read_text()
if '<string name="app_name">Cinema Taverna</string>' not in text:
    assert text.count('<string name="app_name">AirPlay Server</string>')==1
    strings.write_text(text.replace('<string name="app_name">AirPlay Server</string>','<string name="app_name">Cinema Taverna</string>',1))
