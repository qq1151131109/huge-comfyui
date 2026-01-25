#!/bin/bash
# aria2c 多线程下载脚本
# 使用 16 线程加速下载

set -e

COMFYUI_ROOT="/mnt/shenglin/huge_banana/ComfyUI"
MODELS_DIR="$COMFYUI_ROOT/models"

# 代理设置
PROXY="http://127.0.0.1:11809"

# aria2c 参数
ARIA2_OPTS="-x 16 -s 16 -k 1M --all-proxy=$PROXY --file-allocation=none --console-log-level=notice"

# 颜色
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

download_file() {
    local url=$1
    local output=$2
    local name=$3

    if [ -f "$output" ]; then
        echo -e "${GREEN}✓ $name 已存在，跳过${NC}"
        return 0
    fi

    echo -e "${YELLOW}>>> 下载 $name${NC}"
    echo "    URL: $url"
    echo "    输出: $output"

    mkdir -p "$(dirname "$output")"
    aria2c $ARIA2_OPTS -o "$output" "$url"

    if [ -f "$output" ]; then
        size=$(du -h "$output" | cut -f1)
        echo -e "${GREEN}✓ $name 下载完成 ($size)${NC}"
    else
        echo "✗ $name 下载失败"
        return 1
    fi
}

echo "=============================================="
echo "  aria2c 多线程下载 (16线程)"
echo "=============================================="
echo ""

# 1. T5 文本编码器 (4.89GB) - 最高频
download_file \
    "https://huggingface.co/comfyanonymous/flux_text_encoders/resolve/main/t5xxl_fp8_e4m3fn.safetensors" \
    "$MODELS_DIR/text_encoders/t5xxl_fp8_e4m3fn.safetensors" \
    "t5xxl_fp8_e4m3fn.safetensors (4.89GB)"

# 2. CLIP Vision (856MB)
download_file \
    "https://huggingface.co/Comfy-Org/sigclip_vision_384/resolve/main/sigclip_vision_patch14_384.safetensors" \
    "$MODELS_DIR/clip_vision/sigclip_vision_patch14_384.safetensors" \
    "sigclip_vision_patch14_384.safetensors (856MB)"

# 3. FLUX dev (11.4GB)
download_file \
    "https://huggingface.co/Comfy-Org/flux1-dev/resolve/main/flux1-dev-fp8.safetensors" \
    "$MODELS_DIR/diffusion_models/FLUX/flux1-dev-fp8.safetensors" \
    "flux1-dev-fp8.safetensors (11.4GB)"

# 4. CLIP Vision ViT-H (2.5GB)
download_file \
    "https://huggingface.co/h94/IP-Adapter/resolve/main/models/image_encoder/model.safetensors" \
    "$MODELS_DIR/clip_vision/clip_vision_vit_h.safetensors" \
    "clip_vision_vit_h.safetensors (2.5GB)"

# 5. FLUX Redux (335MB)
download_file \
    "https://huggingface.co/black-forest-labs/FLUX.1-Redux-dev/resolve/main/flux1-redux-dev.safetensors" \
    "$MODELS_DIR/style_models/flux1-redux-dev.safetensors" \
    "flux1-redux-dev.safetensors (335MB)"

echo ""
echo "=============================================="
echo "  下载完成!"
echo "=============================================="
echo ""
echo "已下载的模型:"
ls -lh "$MODELS_DIR/text_encoders/"*.safetensors 2>/dev/null
ls -lh "$MODELS_DIR/clip/"*.safetensors 2>/dev/null
ls -lh "$MODELS_DIR/clip_vision/"*.safetensors 2>/dev/null
ls -lh "$MODELS_DIR/vae/"*.safetensors 2>/dev/null
ls -lh "$MODELS_DIR/diffusion_models/FLUX/"*.safetensors 2>/dev/null
ls -lh "$MODELS_DIR/style_models/"*.safetensors 2>/dev/null
