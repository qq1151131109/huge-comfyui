#!/usr/bin/env python3
"""
ComfyUI 模型批量下载脚本
优先使用国内镜像 (hf-mirror.com)
"""

import os
import subprocess
import sys
from pathlib import Path

# 基础路径
MODELS_BASE = Path("/mnt/shenglin/huge_banana/ComfyUI/models")

# HuggingFace 镜像设置
HF_MIRROR = "https://hf-mirror.com"
HF_ORIGINAL = "https://huggingface.co"

# 模型下载配置
# 格式: (目标路径, HuggingFace仓库, 文件名, 优先级)
# 优先级: 1=核心必需, 2=常用, 3=可选

MODELS_CONFIG = [
    # ============ TextEncoder (文本编码器) ============
    ("text_encoders", "Comfy-Org/Wan_2.1_ComfyUI_repackaged", "split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors", "umt5_xxl_fp8_e4m3fn_scaled(Org).safetensors", 1),
    ("text_encoders", "Comfy-Org/Wan_2.1_ComfyUI_repackaged", "split_files/text_encoders/umt5-xxl-enc-bf16.safetensors", "umt5-xxl-enc-bf16.safetensors", 1),
    ("text_encoders", "Comfy-Org/flux1-dev", "text_encoder/t5xxl_fp8_e4m3fn.safetensors", "t5xxl_fp8_e4m3fn.safetensors", 1),
    ("text_encoders", "Comfy-Org/flux1-dev", "text_encoder/t5xxl_fp8_e4m3fn_scaled.safetensors", "t5xxl_fp8_e4m3fn_scaled.safetensors", 2),
    ("text_encoders", "Comfy-Org/flux1-dev", "text_encoder/t5xxl_fp16.safetensors", "t5xxl_fp16.safetensors", 2),

    # ============ CLIP Vision ============
    ("clip_vision", "Comfy-Org/sigclip_vision_384", "sigclip_vision_patch14_384.safetensors", "sigclip_vision_patch14_384.safetensors", 1),
    ("clip_vision", "laion/CLIP-ViT-H-14-laion2B-s32B-b79K", "open_clip_pytorch_model.safetensors", "clip_vision_vit_h.safetensors", 1),
    ("clip_vision", "openai/clip-vit-large-patch14", "model.safetensors", "clip_vision_h.safetensors", 2),

    # ============ VAE ============
    ("vae", "Comfy-Org/Wan_2.1_ComfyUI_repackaged", "split_files/vae/wan_2.1_vae.safetensors", "wan_2.1_vae.safetensors", 1),
    ("vae", "Comfy-Org/Wan_2.1_ComfyUI_repackaged", "split_files/vae/Wan2_1_VAE_bf16.safetensors", "Wan2_1_VAE_bf16.safetensors", 1),
    ("vae", "Comfy-Org/Qwen2.5-VL-7B-Instruct_comfyui_repackaged", "split_files/vae/qwen_image_vae.safetensors", "qwen_image_vae.safetensors", 1),
    ("vae", "black-forest-labs/FLUX.1-dev", "ae.safetensors", "flux_vae.safetensors", 2),

    # ============ DiffusionModel - FLUX ============
    ("diffusion_models/FLUX", "Comfy-Org/flux1-dev", "flux1-dev-fp8.safetensors", "flux1-dev-fp8.safetensors", 1),
    ("diffusion_models/FLUX", "Kijai/flux-fp8", "flux1-dev-kontext_fp8_scaled.safetensors", "flux1-dev-kontext_fp8_scaled.safetensors", 1),
    ("diffusion_models/FLUX", "black-forest-labs/FLUX.1-Fill-dev", "flux1-fill-dev.safetensors", "flux1-fill-dev.safetensors", 2),

    # ============ DiffusionModel - Qwen ============
    ("diffusion_models", "Comfy-Org/Qwen2.5-VL-7B-Instruct_comfyui_repackaged", "split_files/diffusion_models/qwen_2.5_vl_7b_fp8_scaled.safetensors", "qwen_2.5_vl_7b_fp8_scaled.safetensors", 1),
    ("diffusion_models", "Comfy-Org/Qwen-Image_comfyui_repackaged", "split_files/diffusion_models/qwen_image_fp8_e4m3fn.safetensors", "qwen_image_fp8_e4m3fn.safetensors", 1),

    # ============ DiffusionModel - Wan 2.1/2.2 ============
    ("diffusion_models", "Comfy-Org/Wan_2.1_ComfyUI_repackaged", "split_files/diffusion_models/wan2_1_i2v_480p_14B_fp8_e4m3fn.safetensors", "Wan2_1-I2V-14B-480P_fp8_e4m3fn.safetensors", 1),
    ("diffusion_models", "Comfy-Org/Wan_2.1_ComfyUI_repackaged", "split_files/diffusion_models/wan2_1_t2v_14B_fp8_e4m3fn.safetensors", "Wan2_1-T2V-14B_fp8_e4m3fn.safetensors", 1),
    ("diffusion_models", "Comfy-Org/Wan_2.2_ComfyUI_repackaged", "split_files/diffusion_models/wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors", "wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors", 1),
    ("diffusion_models", "Comfy-Org/Wan_2.2_ComfyUI_repackaged", "split_files/diffusion_models/wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors", "wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors", 1),
    ("diffusion_models", "Comfy-Org/Wan_2.2_ComfyUI_repackaged", "split_files/diffusion_models/wan2.2_t2v_low_noise_14B_fp8_scaled.safetensors", "wan2.2_t2v_low_noise_14B_fp8_scaled.safetensors", 1),
    ("diffusion_models", "Comfy-Org/Wan_2.2_ComfyUI_repackaged", "split_files/diffusion_models/wan2.2_t2v_high_noise_14B_fp8_scaled.safetensors", "wan2.2_t2v_high_noise_14B_fp8_scaled.safetensors", 2),

    # ============ ControlNet ============
    ("controlnet/SDXL", "InstantX/InstantID", "ControlNetModel/diffusion_pytorch_model.safetensors", "control_instant_id_sdxl.safetensors", 2),
    ("controlnet/FLUX", "Shakker-Labs/FLUX.1-dev-ControlNet-Union-Pro", "diffusion_pytorch_model.safetensors", "FLUX.1-dev-ControlNet-Union-Pro-v2.safetensors", 2),

    # ============ Style Models (Redux) ============
    ("style_models", "black-forest-labs/FLUX.1-Redux-dev", "flux1-redux-dev.safetensors", "flux1-redux-dev.safetensors", 2),

    # ============ Upscale Models ============
    ("upscale_models", "gemasai/2x_NMKD_Superscale", "2xNomosUni_esrgan_multijpg.pth", "2xNomosUni_esrgan_multijpg.pth", 2),

    # ============ IPAdapter ============
    ("ipadapter", "InstantX/InstantID", "ip-adapter.bin", "InstantID_ip-adapter.bin", 2),

    # ============ Other Important Models ============
    ("ultralytics/bbox", "Bingsu/adetailer", "face_yolov8m.pt", "face_yolov8m.pt", 2),
    ("sams", "facebook/sam2-hiera-base-plus", "sam2_hiera_base_plus.pt", "sam2_hiera_base_plus.safetensors", 3),
]

# Civitai 模型 (需要代理)
CIVITAI_MODELS = [
    # (目标路径, civitai_model_id, version_id, 文件名)
    ("diffusion_models/FLUX", "618486", None, "FLUX.1-Turbo-Alpha 8步.safetensors"),
    ("loras/万相特效lora", "1295569", None, "lightx2v相关lora"),
]


def download_with_wget(url: str, output_path: Path, use_mirror: bool = True) -> bool:
    """使用 wget 下载文件"""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if output_path.exists():
        print(f"  [跳过] 文件已存在: {output_path.name}")
        return True

    # 替换为镜像地址
    if use_mirror and HF_ORIGINAL in url:
        url = url.replace(HF_ORIGINAL, HF_MIRROR)

    print(f"  [下载] {output_path.name}")
    print(f"    URL: {url}")

    cmd = [
        "wget", "-c", "--progress=bar:force",
        "-O", str(output_path),
        url
    ]

    try:
        result = subprocess.run(cmd, check=True)
        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"  [错误] 下载失败: {e}")
        if output_path.exists() and output_path.stat().st_size == 0:
            output_path.unlink()
        return False


def download_hf_model(target_dir: str, repo: str, file_path: str, output_name: str, use_mirror: bool = True) -> bool:
    """从 HuggingFace 下载模型"""
    base_url = HF_MIRROR if use_mirror else HF_ORIGINAL
    url = f"{base_url}/{repo}/resolve/main/{file_path}"
    output_path = MODELS_BASE / target_dir / output_name

    return download_with_wget(url, output_path, use_mirror=False)  # URL已经是镜像


def main():
    print("=" * 60)
    print("ComfyUI 模型批量下载工具")
    print("使用国内镜像: hf-mirror.com")
    print("=" * 60)

    # 检查 wget
    try:
        subprocess.run(["wget", "--version"], capture_output=True, check=True)
    except FileNotFoundError:
        print("错误: 需要安装 wget")
        sys.exit(1)

    # 按优先级分组
    priority_1 = [(t, r, f, o) for t, r, f, o, p in MODELS_CONFIG if p == 1]
    priority_2 = [(t, r, f, o) for t, r, f, o, p in MODELS_CONFIG if p == 2]
    priority_3 = [(t, r, f, o) for t, r, f, o, p in MODELS_CONFIG if p == 3]

    total = len(MODELS_CONFIG)
    success = 0
    failed = []

    print(f"\n总共 {total} 个模型待下载")
    print(f"  优先级1 (核心): {len(priority_1)} 个")
    print(f"  优先级2 (常用): {len(priority_2)} 个")
    print(f"  优先级3 (可选): {len(priority_3)} 个")

    # 下载优先级1
    print("\n" + "=" * 40)
    print("下载核心模型 (优先级1)")
    print("=" * 40)
    for target_dir, repo, file_path, output_name in priority_1:
        if download_hf_model(target_dir, repo, file_path, output_name):
            success += 1
        else:
            failed.append(output_name)

    # 下载优先级2
    print("\n" + "=" * 40)
    print("下载常用模型 (优先级2)")
    print("=" * 40)
    for target_dir, repo, file_path, output_name in priority_2:
        if download_hf_model(target_dir, repo, file_path, output_name):
            success += 1
        else:
            failed.append(output_name)

    # 下载优先级3
    print("\n" + "=" * 40)
    print("下载可选模型 (优先级3)")
    print("=" * 40)
    for target_dir, repo, file_path, output_name in priority_3:
        if download_hf_model(target_dir, repo, file_path, output_name):
            success += 1
        else:
            failed.append(output_name)

    # 总结
    print("\n" + "=" * 60)
    print("下载完成!")
    print(f"成功: {success}/{total}")
    if failed:
        print(f"失败: {len(failed)} 个")
        for f in failed:
            print(f"  - {f}")
    print("=" * 60)


if __name__ == "__main__":
    main()
