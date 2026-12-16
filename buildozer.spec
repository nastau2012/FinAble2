[app]

# (str) Title of your application
title = FinAble

# (str) Package name
package.name = finable

# (str) Package domain (needed for android/ios packaging)
package.domain = org.student

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,jpeg,ttf,txt,md,json,csv

# (list) List of inclusions using pattern matching
source.include_patterns = assets/*,assets/fonts/*,assets/icons/*,assets/icons/png/*

# (list) Source files to exclude
source.exclude_exts = spec
source.exclude_dirs = tests, bin, .buildozer, __pycache__, .venv, venv, .git
source.exclude_patterns = *.pyc,__pycache__/*,.venv/*,venv/*

# (str) Application versioning (method 1)
version = 1.0.0

# (list) Application requirements
requirements = python3,kivy==2.3.1,openpyxl,pillow,android,pyjnius

# (str) Custom source folders for requirements
# requirements.source.kivy = ../../kivy

# (str) Presplash of the application
#presplash.filename = %(source.dir)s/assets/presplash.png

# (str) Icon of the application
#icon.filename = %(source.dir)s/assets/icon.png

# (str) Supported orientation
orientation = portrait

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (list) Permissions
android.permissions = INTERNET, WRITE_EXTERNAL_STORAGE, READ_EXTERNAL_STORAGE

# (int) Target Android API
android.api = 33

# (int) Minimum API
android.minapi = 26

# (str) Android NDK version to use
#android.ndk = 25b

# (bool) If True, skip trying to update the Android sdk
#android.skip_update = False

# (str) Android entry point
#android.entrypoint = org.kivy.android.PythonActivity

# (list) The Android archs to build for
android.archs = arm64-v8a

# (bool) enables Android logcat logs
android.logcat_filters = *:S python:D

# (bool) Copy library instead of making a libpymodules.so
#android.copy_libs = 1

# (str) The Android arch to build for (deprecated, use android.archs)
#android.arch = arm64-v8a

# (bool) enables Android logcat logs with python
android.accept_sdk_license = True

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug)
log_level = 2

# (int) Display warning if buildozer is run as root
warn_on_root = 1

# (str) Path to build artifact storage
# build_dir = ./.buildozer

# (str) Path to build result (i.e. .apk, .aab)
# bin_dir = ./bin
