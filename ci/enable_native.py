#!/usr/bin/env python3
"""Enable the native (CMake/NDK) build in app/build.gradle for CI.

The source distribution ships with the externalNativeBuild blocks commented out.
Usage: enable_native.py <abi> <ndk-version>
"""
import re, sys
abi, ndk = sys.argv[1], sys.argv[2]
p = "yabause/src/android/app/build.gradle"
s = open(p, encoding="utf-8").read()

# 1) defaultConfig block (commented out with /* ... */)
m = re.search(r"/\*\s*(externalNativeBuild \{.*?abiFilters 'armeabi-v7a'\s*\}\s*)\*/", s, re.S)
assert m, "defaultConfig native block not found"
blk = m.group(1).replace("armeabi-v7a", abi)
# The stock SH2 dynarec is not available for Android; this project uses the devMiyax dynarec.
# Without this, CMake defines SH2_DYNAREC=0 on aarch64 and `#if defined(SH2_DYNAREC)` still fires.
blk = blk.replace('"-DYAB_WANT_DYNAREC_DEVMIYAX=TRUE"', '"-DYAB_WANT_DYNAREC_DEVMIYAX=TRUE","-DSH2_DYNAREC=OFF"')
if abi == "arm64-v8a":
    blk = blk.replace('"-DANDROID_NATIVE_API_LEVEL=19"', '"-DANDROID_NATIVE_API_LEVEL=24"')
s = s.replace(m.group(0), blk)

# 2) top-level externalNativeBuild { cmake { path ... } }
m2 = re.search(r"/\*\s*(externalNativeBuild \{\s*cmake \{\s*path '../../../CMakeLists.txt'\s*\}\s*\}\s*)\*/", s, re.S)
assert m2, "top-level native block not found"
s = s.replace(m2.group(0), m2.group(1))

# 2b) debug signing: take the passwords from the environment when a persistent key is supplied
m3 = re.search(r"(debug \{\s*storeFile file\(\"../debug-yabara.keystore\"\)\s*)storePassword \"android\"(\s*keyAlias \"androiddebugkey\"\s*)keyPassword \"android\"", s)
assert m3, "debug signingConfig not found"
s = s.replace(m3.group(0), m3.group(1) + "storePassword System.getenv('YABA_KS_PASS') ?: 'android'" + m3.group(2) + "keyPassword System.getenv('YABA_KS_PASS') ?: 'android'")

# 3) pin NDK
s = s.replace("buildToolsVersion '36.0.0'", "buildToolsVersion '36.0.0'\n    ndkVersion '%s'" % ndk, 1)
open(p, "w", encoding="utf-8").write(s)
print("native build enabled for", abi)
