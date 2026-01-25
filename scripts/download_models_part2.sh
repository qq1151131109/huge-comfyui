#!/bin/bash
# ComfyUI DiffusionModel 下载脚本 - Part 2
# 使用国内镜像 hf-mirror.com

set -e

MODELS_BASE="/mnt/shenglin/huge_banana/ComfyUI/models"
HF_MIRROR="https://hf-mirror.com"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

download_hf() {
    local target_dir="$1"
    local repo="$2"
    local file_path="$3"
    local output_name="${4:-$(basename $file_path)}"

    local full_dir="${MODELS_BASE}/${target_dir}"
    local output_path="${full_dir}/${output_name}"

    mkdir -p "$full_dir"

    if [ -f "$output_path" ]; then
        echo -e "${YELLOW}[跳过]${NC} 已存在: $output_name"
        return 0
    fi

    local url="${HF_MIRROR}/${repo}/resolve/main/${file_path}"
    echo -e "${GREEN}[下载]${NC} $output_name"
    echo "  URL: $url"

    wget -c --progress=bar:force -O "$output_path" "$url" || {
        echo -e "${RED}[失败]${NC} $output_name"
        rm -f "$output_path"
        return 1
    }
}

echo "=============================================="
echo "DiffusionModel 下载 - FLUX 系列"
echo "=============================================="

# ============ FLUX 模型 ============
download_hf "diffusion_models/FLUX" "Comfy-Org/flux1-dev" \
    "flux1-dev-fp8.safetensors"

download_hf "diffusion_models/FLUX" "Kijai/flux-fp8" \
    "flux1-dev-kontext_fp8_scaled.safetensors"

download_hf "diffusion_models/FLUX" "black-forest-labs/FLUX.1-Fill-dev" \
    "flux1-fill-dev.safetensors"

download_hf "diffusion_models/FLUX" "Comfy-Org/flux1-kontext-dev" \
    "flux1-kontext-dev.safetensors"

echo ""
echo "=============================================="
echo "DiffusionModel 下载 - Qwen 系列"
echo "=============================================="

download_hf "diffusion_models" "Comfy-Org/Qwen2.5-VL-7B-Instruct_comfyui_repackaged" \
    "split_files/diffusion_models/qwen_2.5_vl_7b_fp8_scaled.safetensors"

download_hf "diffusion_models" "Comfy-Org/Qwen-Image_comfyui_repackaged" \
    "split_files/diffusion_models/qwen_image_fp8_e4m3fn.safetensors"

download_hf "diffusion_models/Qwen" "Comfy-Org/Qwen-Image-Edit_comfyui_repackaged" \
    "split_files/diffusion_models/Qwen-Image-Edit-2509_fp8_e4m3fn.safetensors"

echo ""
echo "=============================================="
echo "DiffusionModel 下载 - Wan 2.1 系列"
echo "=============================================="

download_hf "diffusion_models" "Comfy-Org/Wan_2.1_ComfyUI_repackaged" \
    "split_files/diffusion_models/wan2_1_i2v_480p_14B_fp8_e4m3fn.safetensors" \
    "Wan2_1-I2V-14B-480P_fp8_e4m3fn.safetensors"

download_hf "diffusion_models" "Comfy-Org/Wan_2.1_ComfyUI_repackaged" \
    "split_files/diffusion_models/wan2_1_i2v_720p_14B_fp8_e4m3fn.safetensors" \
    "Wan2_1-I2V-14B-720P_fp8_e4m3fn.safetensors"

download_hf "diffusion_models" "Comfy-Org/Wan_2.1_ComfyUI_repackaged" \
    "split_files/diffusion_models/wan2_1_t2v_14B_fp8_e4m3fn.safetensors" \
    "Wan2_1-T2V-14B_fp8_e4m3fn.safetensors"

echo ""
echo "=============================================="
echo "DiffusionModel 下载 - Wan 2.2 系列"
echo "=============================================="

download_hf "diffusion_models" "Comfy-Org/Wan_2.2_ComfyUI_repackaged" \
    "split_files/diffusion_models/wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors"

download_hf "diffusion_models" "Comfy-Org/Wan_2.2_ComfyUI_repackaged" \
    "split_files/diffusion_models/wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors"

download_hf "diffusion_models" "Comfy-Org/Wan_2.2_ComfyUI_repackaged" \
    "split_files/diffusion_models/wan2.2_t2v_low_noise_14B_fp8_scaled.safetensors"

download_hf "diffusion_models" "Comfy-Org/Wan_2.2_ComfyUI_repackaged" \
    "split_files/diffusion_models/wan2.2_t2v_high_noise_14B_fp8_scaled.safetensors"

# Wan 2.2 Kijai 版本
download_hf "diffusion_models/WAN2.2" "Kijai/WanVideo_comfy" \
    "Wan2_2-I2V-A14B-HIGH_fp8_e4m3fn_scaled_KJ.safetensors"

download_hf "diffusion_models/WAN2.2" "Kijai/WanVideo_comfy" \
    "Wan2_2-I2V-A14B-LOW_fp8_e4m3fn_scaled_KJ.safetensors"

download_hf "diffusion_models/WAN2.2" "Kijai/WanVideo_comfy" \
    "Wan2_2-T2V-A14B-LOW_fp8_e4m3fn_scaled_KJ.safetensors"

download_hf "diffusion_models/WAN2.2" "Kijai/WanVideo_comfy" \
    "Wan2_2-T2V-A14B_HIGH_fp8_e4m3fn_scaled_KJ.safetensors"

echo ""
echo "========== DiffusionModel 下载完成 =========="
