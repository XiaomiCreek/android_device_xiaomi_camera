# Xiaomi Camera for POCO M7 4G / Redmi 15 4G (creek)

This repository contains the device-side MIUI Camera integration: product
configuration, permissions, SELinux policy, and compatibility shims. The
companion `XiaomiCreek/android_vendor_xiaomi_camera` repository owns the APK
and proprietary libraries.

## Repositories

Clone both repositories at the matching branch:

```sh
git clone -b bka https://github.com/XiaomiCreek/android_device_xiaomi_camera.git device/xiaomi/camera
git clone -b bka https://github.com/XiaomiCreek/android_vendor_xiaomi_camera.git vendor/xiaomi/camera
```

The ROM product should inherit this repository's `miuicamera.mk` entry point:

```makefile
$(call inherit-product-if-exists, device/xiaomi/camera/miuicamera.mk)
```

That entry point includes the camera product packages and device-side policy.
It does not add unrelated device features.

## Proprietary files

The proprietary file list includes MIUI Camera post-processing and MiSys
service dependencies. The blobs are not sourced from another device tree; they
must be extracted from a matching creek stock firmware dump:

```sh
python3 extract-files.py /path/to/stock-dump
python3 extract-files.py --regenerate_makefiles
```

The extraction regenerates `vendor/xiaomi/camera/creek-vendor.mk` and populates
the companion vendor repository. Do not build the MiSys-enabled integration
until those extracted vendor files are present.

## Repository ownership

- Device-camera repository: permissions, sysconfig, properties, SELinux policy,
  extraction rules, and shims.
- Vendor-camera repository: MIUI Camera APK, proprietary libraries, and the
  MiSys AIDL VINTF manifest.

Camera-specific changes belong in these repositories rather than in the creek
device tree. The main device product only needs the include shown above.
