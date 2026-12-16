[app]

title = FinAble
package.name = finable
package.domain = org.student

source.dir = .
source.include_exts = py,png,jpg,jpeg,ttf,txt,md,json,csv
source.include_patterns = assets/*,assets/fonts/*,assets/icons/*,assets/icons/png/*
source.exclude_exts = spec
source.exclude_dirs = tests, bin, .buildozer, __pycache__, .venv, venv, .git
source.exclude_patterns = *.pyc,__pycache__/*,.venv/*,venv/*

version = 1.0.0

requirements = python3,kivy==2.3.1,openpyxl,pillow,android,pyjnius

orientation = portrait
fullscreen = 0

android.permissions = INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE

android.api = 34
android.minapi = 26
android.ndk = 25b
android.sdk = 34
android.build_tools_version = 34.0.0
android.archs = arm64-v8a
android.accept_sdk_license = True
android.logcat_filters = *:S python:D

[buildozer]
log_level = 2
warn_on_root = 0
