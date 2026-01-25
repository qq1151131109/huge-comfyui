#!/bin/bash
# ComfyUI 模型批量下载 - 主脚本
# 使用国内镜像 hf-mirror.com 加速下载

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "=============================================="
echo "ComfyUI 模型批量下载工具"
echo "=============================================="
echo ""
echo "使用国内镜像: hf-mirror.com"
echo "无需开启代理即可高速下载"
echo ""
echo "下载内容:"
echo "  - TextEncoder (文本编码器)"
echo "  - CLIP / CLIP Vision"
echo "  - VAE"
echo "  - DiffusionModel (FLUX, Qwen, Wan)"
echo "  - ControlNet"
echo "  - Style Models"
echo "  - Upscale Models"
echo "  - IPAdapter"
echo "  - 其他常用模型"
echo ""
echo "=============================================="
echo ""

# 确保脚本可执行
chmod +x "$SCRIPT_DIR/download_models_part1.sh"
chmod +x "$SCRIPT_DIR/download_models_part2.sh"
chmod +x "$SCRIPT_DIR/download_models_part3.sh"

echo "开始下载 Part 1: 基础模型 (TextEncoder, CLIP, VAE)..."
bash "$SCRIPT_DIR/download_models_part1.sh"

echo ""
echo "开始下载 Part 2: DiffusionModel (FLUX, Qwen, Wan)..."
bash "$SCRIPT_DIR/download_models_part2.sh"

echo ""
echo "开始下载 Part 3: 其他模型 (ControlNet, LoRA, Upscale等)..."
bash "$SCRIPT_DIR/download_models_part3.sh"

echo ""
echo "=============================================="
echo "全部下载完成!"
echo "=============================================="
echo ""
echo "模型存放位置: /mnt/shenglin/huge_banana/ComfyUI/models/"
echo ""
echo "如果有模型下载失败，可以单独运行对应的脚本重试:"
echo "  bash $SCRIPT_DIR/download_models_part1.sh"
echo "  bash $SCRIPT_DIR/download_models_part2.sh"
echo "  bash $SCRIPT_DIR/download_models_part3.sh"
echo ""
