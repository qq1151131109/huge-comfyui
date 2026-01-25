#!/bin/bash
# ComfyUI 模型批量下载脚本
# 使用国内镜像 hf-mirror.com 加速下载

set -e

MODELS_BASE="/mnt/shenglin/huge_banana/ComfyUI/models"
HF_MIRROR="https://hf-mirror.com"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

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
echo "ComfyUI 模型批量下载工具"
echo "使用国内镜像: hf-mirror.com"
echo "=============================================="

# ============ TextEncoder (文本编码器) ============
echo ""
echo "========== TextEncoder =========="

download_hf "text_encoders" "Comfy-Org/Wan_2.1_ComfyUI_repackaged" \
    "split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors" \
    "umt5_xxl_fp8_e4m3fn_scaled(Org).safetensors"

download_hf "text_encoders" "Comfy-Org/Wan_2.1_ComfyUI_repackaged" \
    "split_files/text_encoders/umt5-xxl-enc-bf16.safetensors"

download_hf "text_encoders" "Comfy-Org/flux1-dev" \
    "text_encoder/t5xxl_fp8_e4m3fn.safetensors"

download_hf "text_encoders" "Comfy-Org/flux1-dev" \
    "text_encoder/t5xxl_fp8_e4m3fn_scaled.safetensors"

download_hf "text_encoders" "Comfy-Org/flux1-dev" \
    "text_encoder/t5xxl_fp16.safetensors"

# ============ CLIP ============
echo ""
echo "========== CLIP =========="

# clip_l.safetensors 已存在，跳过

# ============ CLIP Vision ============
echo ""
echo "========== CLIP Vision =========="

# sigclip_vision_patch14_384.safetensors 已存在，跳过

download_hf "clip_vision" "laion/CLIP-ViT-H-14-laion2B-s32B-b79K" \
    "open_clip_pytorch_model.safetensors" "clip_vision_vit_h.safetensors"

download_hf "clip_vision" "Comfy-Org/clip_vision_models" \
    "clip_vision_h.safetensors"

download_hf "clip_vision" "Comfy-Org/clip_vision_models" \
    "open-clip-xlm-roberta-large-vit-huge-14_fp16.safetensors"

download_hf "clip_vision" "laion/CLIP-ViT-H-14-laion2B-s32B-b79K" \
    "open_clip_pytorch_model.safetensors" "CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors"

# ============ VAE ============
echo ""
echo "========== VAE =========="

# wan_2.1_vae.safetensors 已存在，跳过

download_hf "vae" "Comfy-Org/Wan_2.1_ComfyUI_repackaged" \
    "split_files/vae/Wan2_1_VAE_bf16.safetensors"

download_hf "vae" "Comfy-Org/Qwen2.5-VL-7B-Instruct_comfyui_repackaged" \
    "split_files/vae/qwen_image_vae.safetensors"

download_hf "vae" "black-forest-labs/FLUX.1-dev" \
    "ae.safetensors" "flux_ae.safetensors"

download_hf "vae" "stabilityai/sd-vae-ft-mse-original" \
    "vae-ft-mse-840000-ema-pruned.safetensors"

echo ""
echo "========== 基础模型下载完成 =========="
echo "继续下载 DiffusionModel..."
