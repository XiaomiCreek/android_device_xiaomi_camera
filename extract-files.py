#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: 2024 The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

import os
import shutil
import zipfile
from typing import Optional

from extract_utils.file import File
from extract_utils.fixups_blob import (
    BlobFixupCtx,
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixups,
    lib_fixups_user_type,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)
from extract_utils.tools import (
    android_root,
    java_path,
)
from extract_utils.utils import run_cmd

namespace_imports = [
    'device/xiaomi/camera',
]


def blob_fixup_dex_jar(
    ctx: BlobFixupCtx,
    file: File,
    file_path: str,
    *args,
    tmp_dir: Optional[str] = None,
    **kwargs,
):
    """Compile a class-only prebuilt JAR into a DEX JAR if classes.dex is missing."""
    with zipfile.ZipFile(file_path, 'r') as zf:
        if 'classes.dex' in zf.namelist():
            return

    assert tmp_dir is not None
    r8_jar = os.path.join(android_root, 'prebuilts/r8/r8.jar')
    out_jar = os.path.join(tmp_dir, os.path.basename(file_path))
    run_cmd(
        [
            java_path,
            '-cp',
            r8_jar,
            'com.android.tools.r8.D8',
            '--release',
            '--min-api',
            '35',
            '--output',
            out_jar,
            file_path,
        ]
    )
    shutil.move(out_jar, file_path)


def lib_fixup_system_suffix(lib: str, partition: str, *args, **kwargs):
    return f'{lib}_{partition}' if partition == 'system' else None


lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
    'vendor.xiaomi.hardware.campostproc@1.0': lib_fixup_system_suffix,
}

blob_fixups: blob_fixups_user_type = {
    'system_ext/framework/vendor.xiaomi.hardware.aidlbgservice-V1-java.jar': blob_fixup()
        .call(blob_fixup_dex_jar)
        .stripzip(),
    'system_ext/lib64/libcamera_algoup_jni.xiaomi.so': blob_fixup()
        .add_needed('libgui_shim_miuicamera.so')
        .sig_replace('08 AD 40 F9', '08 A9 40 F9'),
    'system_ext/lib64/libcamera_mianode_jni.xiaomi.so': blob_fixup()
        .add_needed('libgui_shim_miuicamera.so'),
    'system/lib64/libmicampostproc_client.so': blob_fixup()
        .remove_needed('libhidltransport.so'),
}  # fmt: skip

module = ExtractUtilsModule(
    'camera',
    'xiaomi',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=namespace_imports,
)

if __name__ == '__main__':
    # Pre-processing hook to combine split MiuiCamera chunks from the dump source before extraction
    import sys
    src_path = next((a for a in sys.argv[1:] if not a.startswith('-')), None)
    if src_path and os.path.isdir(src_path):
        split_dir = os.path.join(src_path, 'product', 'priv-app', 'MiuiCamera')
        target_apk = os.path.join(split_dir, 'MiuiCamera.apk')
        chunk_aa = os.path.join(split_dir, 'MiuiCamera.apk.aa')

        if os.path.exists(chunk_aa) and not os.path.exists(target_apk):
            print("Recombining split MiuiCamera chunks from dump directory...")
            with open(target_apk, 'wb') as outfile:
                for suffix in ['aa', 'ab', 'ac', 'ad']:
                    chunk_file = os.path.join(split_dir, f'MiuiCamera.apk.{suffix}')
                    if os.path.exists(chunk_file):
                        with open(chunk_file, 'rb') as infile:
                            shutil.copyfileobj(infile, outfile)
            print("Successfully recombined MiuiCamera.apk for extraction.")

    utils = ExtractUtils.device(module)
    utils.run()