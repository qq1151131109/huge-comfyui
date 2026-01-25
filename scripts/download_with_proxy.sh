#!/bin/bash
# ComfyUI 模型批量下载脚本
# 使用代理从 HuggingFace 高速下载

set -e

MODELS_BASE="/mnt/shenglin/huge_banana/ComfyUI/models"
HF_URL="https://huggingface.co"

# 代理设置
export http_proxy="http://127.0.0.1:11809"
export https_proxy="http://127.0.0.1:11809"
export HTTP_PROXY="http://127.0.0.1:11809"
export HTTPS_PROXY="http://127.0.0.1:11809"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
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

    local url="${HF_URL}/${repo}/resolve/main/${file_path}"
    echo -e "${GREEN}[下载]${NC} $output_name"
    echo -e "  ${BLUE}URL:${NC} $url"

    wget -c --progress=bar:force -O "$output_path" "$url" || {
        echo -e "${RED}[失败]${NC} $output_name"
        rm -f "$output_path"
        return 1
    }
    echo ""
}

echo "=============================================="
echo "ComfyUI 模型批量下载工具"
echo "使用代理: http://127.0.0.1:11809"
echo "=============================================="
echo ""

# 检查代理是否可用
echo "检查代理连接..."
if curl -s --proxy http://127.0.0.1:11809 -I https://huggingface.co 2>&1 | grep -q "200"; then
    echo -e "${GREEN}代理连接正常!${NC}"
else
    echo -e "${RED}警告: 代理可能未启动，请先运行 proxy-on${NC}"
    echo "继续尝试下载..."
fi
echo ""

# ============ TextEncoder (文本编码器) ============
echo "=========================================="
echo "TextEncoder (文本编码器)"
echo "=========================================="

download_hf "text_encoders" "Comfy-Org/Wan_2.1_ComfyUI_repackaged" \
    "split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors" \
    "umt5_xxl_fp8_e4m3fn_scaled(Org).safetensors"

download_hf "text_encoders" "Comfy-Org/Wan_2.1_ComfyUI_repackaged" \
    "split_files/text_encoders/umt5-xxl-enc-bf16.safetensors"

download_hf "text_encoders" "Comfy-Org/flux1-dev" \
    "split_files/text_encoders/t5xxl_fp8_e4m3fn.safetensors"

download_hf "text_encoders" "Comfy-Org/flux1-dev" \
    "split_files/text_encoders/t5xxl_fp8_e4m3fn_scaled.safetensors"

download_hf "text_encoders" "Comfy-Org/flux1-dev" \
    "split_files/text_encoders/t5xxl_fp16.safetensors"

# ============ CLIP Vision ============
echo ""
echo "=========================================="
echo "CLIP Vision"
echo "=========================================="

download_hf "clip_vision" "Comfy-Org/sigclip_vision_384" \
    "sigclip_vision_patch14_384.safetensors"

download_hf "clip_vision" "laion/CLIP-ViT-H-14-laion2B-s32B-b79K" \
    "open_clip_pytorch_model.safetensors" "clip_vision_vit_h.safetensors"

download_hf "clip_vision" "Comfy-Org/clip_vision_models" \
    "clip_vision_h.safetensors"

download_hf "clip_vision" "Comfy-Org/clip_vision_models" \
    "open-clip-xlm-roberta-large-vit-huge-14_fp16.safetensors"

# ============ VAE ============
echo ""
echo "=========================================="
echo "VAE"
echo "=========================================="

download_hf "vae" "Comfy-Org/Wan_2.1_ComfyUI_repackaged" \
    "split_files/vae/wan_2.1_vae.safetensors"

download_hf "vae" "Comfy-Org/Wan_2.1_ComfyUI_repackaged" \
    "split_files/vae/Wan2_1_VAE_bf16.safetensors"

download_hf "vae" "Comfy-Org/Qwen2.5-VL-7B-Instruct_comfyui_repackaged" \
    "split_files/vae/qwen_image_vae.safetensors"

download_hf "vae" "black-forest-labs/FLUX.1-dev" \
    "ae.safetensors" "flux_ae.safetensors"

# ============ DiffusionModel - FLUX ============
echo ""
echo "=========================================="
echo "DiffusionModel - FLUX"
echo "=========================================="

download_hf "diffusion_models/FLUX" "Comfy-Org/flux1-dev" \
    "flux1-dev-fp8.safetensors"

download_hf "diffusion_models/FLUX" "Kijai/flux-fp8" \
    "flux1-dev-kontext_fp8_scaled.safetensors"

download_hf "diffusion_models/FLUX" "Comfy-Org/flux1-kontext-dev" \
    "flux1-kontext-dev.safetensors"

# ============ DiffusionModel - Qwen ============
echo ""
echo "=========================================="
echo "DiffusionModel - Qwen"
echo "=========================================="

download_hf "diffusion_models" "Comfy-Org/Qwen2.5-VL-7B-Instruct_comfyui_repackaged" \
    "split_files/diffusion_models/qwen_2.5_vl_7b_fp8_scaled.safetensors"

download_hf "diffusion_models" "Comfy-Org/Qwen-Image_comfyui_repackaged" \
    "split_files/diffusion_models/qwen_image_fp8_e4m3fn.safetensors"

download_hf "diffusion_models/Qwen" "Comfy-Org/Qwen-Image-Edit_comfyui_repackaged" \
    "split_files/diffusion_models/Qwen-Image-Edit-2509_fp8_e4m3fn.safetensors"

# ============ DiffusionModel - Wan 2.1 ============
echo ""
echo "=========================================="
echo "DiffusionModel - Wan 2.1"
echo "=========================================="

download_hf "diffusion_models" "Comfy-Org/Wan_2.1_ComfyUI_repackaged" \
    "split_files/diffusion_models/wan2_1_i2v_480p_14B_fp8_e4m3fn.safetensors" \
    "Wan2_1-I2V-14B-480P_fp8_e4m3fn.safetensors"

download_hf "diffusion_models" "Comfy-Org/Wan_2.1_ComfyUI_repackaged" \
    "split_files/diffusion_models/wan2_1_i2v_720p_14B_fp8_e4m3fn.safetensors" \
    "Wan2_1-I2V-14B-720P_fp8_e4m3fn.safetensors"

download_hf "diffusion_models" "Comfy-Org/Wan_2.1_ComfyUI_repackaged" \
    "split_files/diffusion_models/wan2_1_t2v_14B_fp8_e4m3fn.safetensors" \
    "Wan2_1-T2V-14B_fp8_e4m3fn.safetensors"

# ============ DiffusionModel - Wan 2.2 ============
echo ""
echo "=========================================="
echo "DiffusionModel - Wan 2.2"
echo "=========================================="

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

# ============ ControlNet ============
echo ""
echo "=========================================="
echo "ControlNet"
echo "=========================================="

download_hf "controlnet/SDXL" "InstantX/InstantID" \
    "ControlNetModel/diffusion_pytorch_model.safetensors" \
    "control_instant_id_sdxl.safetensors"

download_hf "controlnet/FLUX" "Shakker-Labs/FLUX.1-dev-ControlNet-Union-Pro" \
    "diffusion_pytorch_model.safetensors" \
    "FLUX.1-dev-ControlNet-Union-Pro-v2.safetensors"

# ============ Style Models ============
echo ""
echo "=========================================="
echo "Style Models (Redux)"
echo "=========================================="

download_hf "style_models" "black-forest-labs/FLUX.1-Redux-dev" \
    "flux1-redux-dev.safetensors"

# ============ IPAdapter ============
echo ""
echo "=========================================="
echo "IPAdapter"
echo "=========================================="

download_hf "ipadapter" "InstantX/InstantID" \
    "ip-adapter.bin" "InstantID_ip-adapter.bin"

# ============ Other Models ============
echo ""
echo "=========================================="
echo "其他常用模型"
echo "=========================================="

download_hf "ultralytics/bbox" "Bingsu/adetailer" \
    "face_yolov8m.pt"

download_hf "pulid" "guozinan/PuLID" \
    "pulid_flux_v0.9.1.safetensors"

echo ""
echo "=============================================="
echo "核心模型下载完成!"
echo "=============================================="
echo ""
echo "模型存放位置: ${MODELS_BASE}"
echo ""
