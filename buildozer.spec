[app]
title = OneClick
package.name = oneclick
package.domain = io.github.siemarbas
source.dir = .
source.include_exts = py,kv,ttf,txt
source.exclude_dirs = tests,docs,bin,.github
version = 2.0
# This release pairs Python 3.11 with Kivy 2.3.0. Newer ones use a Python that Kivy 2.3.0 can't build on.
p4a.branch = v2024.01.21
requirements = python3,kivy==2.3.0,requests==2.31.0,urllib3==2.2.1,certifi,idna,chardet==5.2.0,beautifulsoup4==4.12.3,soupsieve==2.5,segno==1.6.6
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 34
android.ndk = 25b
android.minapi = 21
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 0
