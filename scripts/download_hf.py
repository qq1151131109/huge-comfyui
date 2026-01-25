#!/usr/bin/env python3
"""
ComfyUI 模型批量下载脚本
使用代理 + huggingface_hub 高速下载
"""

import os
import sys
import shutil
from pathlib import Path

# 设置代理
os.environ['http_proxy'] = 'http://127.0.0.1:11809'
os.environ['https_proxy'] = 'http://127.0.0.1:11809'
os.environ['HTTP_PROXY'] = 'http://127.0.0.1:11809'
os.environ['HTTPS_PROXY'] = 'http://127.0.0.1:11809'

from huggingface_hub import hf_hub_download, HfApi

MODELS_BASE = Path("/mnt/shenglin/huge_banana/ComfyUI/models")

def download_model(repo_id: str, filename: str, target_dir: str, output_name: str = None):
    """下载单个模型文件"""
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
        # 下载到缓存
        cache_path = hf_hub_download(
            repo_id=repo_id,
            filename=filename,
            local_dir=None,  # 使用默认缓存
        )

        # 复制到目标位置
        shutil.copy2(cache_path, target_path)
        print(f"  [完成] -> {target_path}")
        return True

    except Exception as e:
        print(f"  [错误] {e}")
        return False


def main():
    print("=" * 60)
    print("ComfyUI 模型批量下载工具")
    print("使用代理: http://127.0.0.1:11809")
    print("=" * 60)
    print()

    # 测试代理
    print("测试代理连接...")
    try:
        api = HfApi()
        api.list_repo_files("Comfy-Org/flux1-dev")
        print("[OK] 代理连接正常!\n")
    except Exception as e:
        print(f"[警告] 代理可能有问题: {e}\n")

    success = 0
    failed = []

    # 模型列表: (repo_id, filename, target_dir, output_name)
    models = [
        # ============ TextEncoder ============
        ("Comfy-Org/Wan_2.1_ComfyUI_repackaged", "split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors", "text_encoders", "umt5_xxl_fp8_e4m3fn_scaled(Org).safetensors"),
        ("Comfy-Org/Wan_2.1_ComfyUI_repackaged", "split_files/text_encoders/umt5_xxl_fp16.safetensors", "text_encoders", "umt5-xxl-enc-bf16.safetensors"),
        ("Comfy-Org/flux1-dev", "text_encoder/t5xxl_fp8_e4m3fn.safetensors", "text_encoders", "t5xxl_fp8_e4m3fn.safetensors"),

        # ============ CLIP Vision ============
        ("Comfy-Org/sigclip_vision_384", "sigclip_vision_patch14_384.safetensors", "clip_vision", None),
        ("laion/CLIP-ViT-H-14-laion2B-s32B-b79K", "open_clip_pytorch_model.safetensors", "clip_vision", "clip_vision_vit_h.safetensors"),

        # ============ VAE ============
        ("Comfy-Org/Wan_2.1_ComfyUI_repackaged", "split_files/vae/wan_2.1_vae.safetensors", "vae", None),
        ("Comfy-Org/Wan_2.1_ComfyUI_repackaged", "split_files/vae/Wan2_1_VAE_bf16.safetensors", "vae", None),
        ("black-forest-labs/FLUX.1-dev", "ae.safetensors", "vae", "flux_ae.safetensors"),

        # ============ FLUX DiffusionModel ============
        ("Comfy-Org/flux1-dev", "flux1-dev-fp8.safetensors", "diffusion_models/FLUX", None),
        ("Kijai/flux-fp8", "flux1-dev-kontext_fp8_scaled.safetensors", "diffusion_models/FLUX", None),

        # ============ Qwen DiffusionModel ============
        ("Comfy-Org/Qwen2.5-VL-7B-Instruct_comfyui_repackaged", "split_files/diffusion_models/qwen_2.5_vl_7b_fp8_scaled.safetensors", "diffusion_models", None),

        # ============ Wan 2.1 DiffusionModel ============
        ("Comfy-Org/Wan_2.1_ComfyUI_repackaged", "split_files/diffusion_models/wan2_1_i2v_480p_14B_fp8_e4m3fn.safetensors", "diffusion_models", "Wan2_1-I2V-14B-480P_fp8_e4m3fn.safetensors"),
        ("Comfy-Org/Wan_2.1_ComfyUI_repackaged", "split_files/diffusion_models/wan2_1_t2v_14B_fp8_e4m3fn.safetensors", "diffusion_models", "Wan2_1-T2V-14B_fp8_e4m3fn.safetensors"),

        # ============ Wan 2.2 DiffusionModel ============
        ("Kijai/WanVideo_comfy", "Wan2_2-I2V-A14B-HIGH_fp8_e4m3fn_scaled_KJ.safetensors", "diffusion_models/WAN2.2", None),
        ("Kijai/WanVideo_comfy", "Wan2_2-I2V-A14B-LOW_fp8_e4m3fn_scaled_KJ.safetensors", "diffusion_models/WAN2.2", None),
        ("Kijai/WanVideo_comfy", "Wan2_2-T2V-A14B-LOW_fp8_e4m3fn_scaled_KJ.safetensors", "diffusion_models/WAN2.2", None),
        ("Kijai/WanVideo_comfy", "Wan2_2-T2V-A14B_HIGH_fp8_e4m3fn_scaled_KJ.safetensors", "diffusion_models/WAN2.2", None),

        # ============ ControlNet ============
        ("InstantX/InstantID", "ControlNetModel/diffusion_pytorch_model.safetensors", "controlnet/SDXL", "control_instant_id_sdxl.safetensors"),

        # ============ Style Models ============
        ("black-forest-labs/FLUX.1-Redux-dev", "flux1-redux-dev.safetensors", "style_models", None),

        # ============ IPAdapter ============
        ("InstantX/InstantID", "ip-adapter.bin", "ipadapter", "InstantID_ip-adapter.bin"),

        # ============ PuLID ============
        ("guozinan/PuLID", "pulid_flux_v0.9.1.safetensors", "pulid", None),
    ]

    print(f"共 {len(models)} 个模型待下载\n")
    print("=" * 60)

    for i, (repo_id, filename, target_dir, output_name) in enumerate(models, 1):
        print(f"\n[{i}/{len(models)}]")
        if download_model(repo_id, filename, target_dir, output_name):
            success += 1
        else:
            failed.append(output_name or filename.split('/')[-1])

    # 总结
    print("\n" + "=" * 60)
    print(f"下载完成! 成功: {success}/{len(models)}")
    if failed:
        print(f"失败 ({len(failed)}):")
        for f in failed:
            print(f"  - {f}")
    print("=" * 60)


if __name__ == "__main__":
    main()
