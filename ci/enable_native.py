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
if abi == "arm64-v8a":
    blk = blk.replace('"-DANDROID_NATIVE_API_LEVEL=19"', '"-DANDROID_NATIVE_API_LEVEL=24"')
s = s.replace(m.group(0), blk)

# 2) top-level externalNativeBuild { cmake { path ... } }
m2 = re.search(r"/\*\s*(externalNativeBuild \{\s*cmake \{\s*path '../../../CMakeLists.txt'\s*\}\s*\}\s*)\*/", s, re.S)
assert m2, "top-level native block not found"
s = s.replace(m2.group(0), m2.group(1))

# 3) pin NDK
s = s.replace("buildToolsVersion '36.0.0'", "buildToolsVersion '36.0.0'\n    ndkVersion '%s'" % ndk, 1)
open(p, "w", encoding="utf-8").write(s)
print("native build enabled for", abi)
