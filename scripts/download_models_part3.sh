#!/bin/bash
# ComfyUI 其他模型下载脚本 - Part 3
# ControlNet, LoRA, Style Models, Upscale 等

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
echo "ControlNet 模型下载"
echo "=============================================="

download_hf "controlnet/SDXL" "InstantX/InstantID" \
    "ControlNetModel/diffusion_pytorch_model.safetensors" \
    "control_instant_id_sdxl.safetensors"

download_hf "controlnet/FLUX" "Shakker-Labs/FLUX.1-dev-ControlNet-Union-Pro" \
    "diffusion_pytorch_model.safetensors" \
    "FLUX.1-dev-ControlNet-Union-Pro-v2.safetensors"

download_hf "controlnet/SD1.5" "lllyasviel/ControlNet-v1-1" \
    "control_v11p_sd15_openpose.pth" \
    "control_v11p_sd15_openpose_fp16.safetensors"

download_hf "controlnet/SD1.5" "lllyasviel/ControlNet-v1-1" \
    "control_v11f1p_sd15_depth.pth" \
    "control_v11f1p_sd15_depth_fp16.safetensors"

echo ""
echo "=============================================="
echo "Style Models (Redux) 下载"
echo "=============================================="

download_hf "style_models" "black-forest-labs/FLUX.1-Redux-dev" \
    "flux1-redux-dev.safetensors"

echo ""
echo "=============================================="
echo "Upscale Models 下载"
echo "=============================================="

download_hf "upscale_models" "gemasai/2x_NMKD_Superscale" \
    "2xNomosUni_esrgan_multijpg.pth"

download_hf "upscale_models" "Lightricks/LTX-Video" \
    "ltx-2-spatial-upscaler-x2-1.0.safetensors"

echo ""
echo "=============================================="
echo "IPAdapter 模型下载"
echo "=============================================="

download_hf "ipadapter" "InstantX/InstantID" \
    "ip-adapter.bin" "InstantID_ip-adapter.bin"

download_hf "ipadapter" "h94/IP-Adapter" \
    "sdxl_models/ip-adapter-plus_sdxl_vit-h.safetensors" \
    "ip-adapter-plus_sdxl_vit-h.safetensors"

echo ""
echo "=============================================="
echo "其他常用模型下载"
echo "=============================================="

# Depth Anything
download_hf "depthanything" "depth-anything/Depth-Anything-V2-Large" \
    "depth_anything_v2_vitl.pth"

# SAM2
download_hf "sams" "facebook/sam2-hiera-base-plus" \
    "sam2_hiera_base_plus.pt" "sam2_hiera_base_plus.safetensors"

download_hf "sams" "facebook/sam2-hiera-large" \
    "sam2_hiera_large.pt" "sam2_hiera_large.safetensors"

# YOLO for face detection
download_hf "ultralytics/bbox" "Bingsu/adetailer" \
    "face_yolov8m.pt"

# DWPose
download_hf "dwpose" "yzd-v/DWPose" \
    "dw-ll_ucoco_384_bs5.torchscript.pt"

download_hf "dwpose" "yzd-v/DWPose" \
    "yolox_l.torchscript.pt"

# PuLID
download_hf "pulid" "guozinan/PuLID" \
    "pulid_flux_v0.9.1.safetensors"

echo ""
echo "=============================================="
echo "所有模型下载完成!"
echo "=============================================="
