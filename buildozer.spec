[app]
title = All In One Vault
package.name = allinonevault
package.domain = org.example
source.dir = .
source.include_exts = py,kv,png,jpg,atlas
version = 0.1.0
requirements = python3,kivy==2.3.1,requests
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 35
android.build_tools_version = 35.0.0
android.minapi = 23
android.archs = arm64-v8a
android.accept_sdk_license = True
android.skip_update = False
android.sdk_path = /usr/local/lib/android/sdk

[buildozer]
log_level = 2
warn_on_root = 1
icon.filename = %(source.dir)s/mobile/assets/icon.png
presplash.filename = %(source.dir)s/mobile/assets/presplash.png
