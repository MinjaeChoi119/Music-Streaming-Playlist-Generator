[app]
title = OneClick
package.name = oneclick
package.domain = io.github.minjaechoi119
source.dir = .
source.include_exts = py,kv,ttf,txt
source.exclude_dirs = tests,docs,bin,.github
version = 2.0
requirements = python3,kivy==2.3.0,requests==2.31.0,urllib3==2.2.1,certifi,idna,chardet==5.2.0,beautifulsoup4==4.12.3,soupsieve==2.5,segno==1.6.6
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 35
android.minapi = 21
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 0
