[app]

title = Ultra Kosmos 2.0
package.name = ultrakosmos2
package.domain = org.ultrakosmos

source.dir = .
source.include_exts = py,png,jpg,jpeg,wav,ogg,mp3,ttf,json,txt

version = 2.0

requirements = python3,kivy,pygame

orientation = portrait
fullscreen = 1

android.api = 33
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a,armeabi-v7a
android.accept_sdk_license = True

[buildozer]

log_level = 2
warn_on_root = 1
