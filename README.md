# Cinema Taverna AirPlay

An unofficial GPL-3.0 customization of [Android AirPlay Server](https://github.com/jqssun/android-airplay-server) for Android TV, based on version 0.0.36 (commit a46cca0a6a1274e9e33c0e750f0f1c1eb1d881ea). This project is not associated with Apple or BenQ.

## Changes

- Preserves the upstream receiver and native decoding stack.
- Dismisses the visible activity 1.5 seconds after the last sender leaves when background operation is enabled.
- Shows the status of the BenQ EAirPlay package and opens Android's application details to manage it without root. Actual enable/disable availability depends on the device's system UI.
- Uses a separate application ID so it can be tested without uninstalling the upstream app.
- Defaults to the Cinema Taverna receiver name and 3840 × 2160 requested resolution. Actual resolution, frame rate and launch behavior depend on sender and hardware.

## Builds and corresponding source

The Actions workflow checks out the pinned upstream commit with all submodules, applies `patch.py`, and builds a debug APK. The workflow publishes separate APK and source artifacts. To build manually, clone the pinned upstream commit recursively, run the patch in its repository root, and follow the upstream build requirements (JDK 21, Android SDK 37, Android NDK 27.0.12077973). The patch is part of the corresponding source. Upstream and embedded libraries retain their own licenses and notices, including GPL-3.0.

This is an experimental personal build. The CI debug signing key is not preserved between runs; a later independently signed build may require uninstalling this custom package before installing the updated build. The original package remains separate.

DRM-protected media isn't supported by the upstream receiver. No firmware modifications or root required.
