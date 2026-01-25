#!/usr/bin/env python3
"""
ComfyUI 模型批量下载脚本
使用 ModelScope 国内镜像，速度快！
"""

import os
import sys
from pathlib import Path

# 设置 ModelScope 缓存目录
os.environ['MODELSCOPE_CACHE'] = '/mnt/shenglin/huge_banana/ComfyUI/models/.modelscope_cache'

from modelscope.hub.snapshot_download import snapshot_download
from modelscope.hub.file_download import model_file_download

MODELS_BASE = Path("/mnt/shenglin/huge_banana/ComfyUI/models")

def download_file(repo_id: str, filename: str, target_dir: str, output_name: str = None):
    """从 ModelScope 下载单个文件"""
    output_name = output_name or filename.split('/')[-1]
    target_path = MODELS_BASE / target_dir / output_name

    if target_path.exists():
        print(f"[跳过] 已存在: {output_name}")
        return True

    target_path.parent.mkdir(parents=True, exist_ok=True)

    print(f"[下载] {output_name}")
    print(f"  仓库: {repo_id}")
    print(f"  文件: {filename}")

    try:
        # 下载到缓存目录
        cache_path = model_file_download(
            model_id=repo_id,
            file_path=filename,
            revision='master'
        )

        # 创建符号链接或复制到目标位置
        import shutil
        shutil.copy2(cache_path, target_path)
        print(f"  [完成] -> {target_path}")
        return True

    except Exception as e:
        print(f"  [错误] {e}")
        return False


def main():
    print("=" * 60)
    print("ComfyUI 模型批量下载工具")
    print("使用 ModelScope 国内镜像 - 高速下载！")
    print("=" * 60)
    print()

    success = 0
    failed = []

    # ============ TextEncoder ============
    print("\n========== TextEncoder ==========")

    models = [
        # (repo_id, filename, target_dir, output_name)
        ("Comfy-Org/flux1-dev", "split_files/text_encoders/t5xxl_fp8_e4m3fn.safetensors", "text_encoders", "t5xxl_fp8_e4m3fn.safetensors"),
        ("Comfy-Org/flux1-dev", "split_files/text_encoders/t5xxl_fp8_e4m3fn_scaled.safetensors", "text_encoders", "t5xxl_fp8_e4m3fn_scaled.safetensors"),
    ]

    for repo_id, filename, target_dir, output_name in models:
        if download_file(repo_id, filename, target_dir, output_name):
            success += 1
        else:
            failed.append(output_name)

    # ============ FLUX DiffusionModel ============
    print("\n========== FLUX DiffusionModel ==========")

    models = [
        ("Comfy-Org/flux1-dev", "flux1-dev-fp8.safetensors", "diffusion_models/FLUX", "flux1-dev-fp8.safetensors"),
    ]

    for repo_id, filename, target_dir, output_name in models:
        if download_file(repo_id, filename, target_dir, output_name):
            success += 1
        else:
            failed.append(output_name)

    # ============ 总结 ============
    print("\n" + "=" * 60)
    print(f"下载完成! 成功: {success}, 失败: {len(failed)}")
    if failed:
        print("失败的模型:")
        for f in failed:
            print(f"  - {f}")
    print("=" * 60)


if __name__ == "__main__":
    main()
