#!/bin/bash
# ComfyUI 模型下载脚本
# 根据模型来源自动切换代理设置，优化下载速度

set -e

COMFYUI_ROOT="/mnt/shenglin/huge_banana/ComfyUI"
MODELS_DIR="$COMFYUI_ROOT/models"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

# 日志函数
log_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }
log_section() { echo -e "\n${CYAN}========== $1 ==========${NC}\n"; }

# 代理控制
enable_proxy() {
    export HTTP_PROXY="http://127.0.0.1:11809"
    export HTTPS_PROXY="http://127.0.0.1:11809"
    export http_proxy="http://127.0.0.1:11809"
    export https_proxy="http://127.0.0.1:11809"
    log_info "代理已启用 (HTTP_PROXY=$HTTP_PROXY)"
}

disable_proxy() {
    unset HTTP_PROXY HTTPS_PROXY http_proxy https_proxy
    log_info "代理已关闭"
}

# 检查依赖
check_dependencies() {
    log_section "检查依赖"

    # 检查 huggingface-cli
    if ! command -v huggingface-cli &> /dev/null; then
        log_warn "huggingface-cli 未安装，正在安装..."
        pip install -U huggingface_hub
    fi

    # 检查 modelscope
    if ! python3 -c "import modelscope" &> /dev/null; then
        log_warn "modelscope 未安装，正在安装..."
        pip install modelscope
    fi

    log_info "依赖检查完成"
}

# 创建目录结构
create_directories() {
    log_section "创建目录结构"

    mkdir -p "$MODELS_DIR"/{diffusion_models,text_encoders,vae,loras,controlnet,clip,clip_vision,ipadapter,upscale_models,style_models,checkpoints}
    mkdir -p "$MODELS_DIR/diffusion_models"/{FLUX,WAN2.2,Qwen,FusionX,remix,lightx2v,wan2.2}
    mkdir -p "$MODELS_DIR/loras"/{万相特效lora,lightx2v}
    mkdir -p "$MODELS_DIR/controlnet"/{SDXL,SD1.5,FLUX,qwen}

    log_info "目录结构创建完成"
}

# ============================================================
# 阿里系模型下载 (使用魔搭社区，关闭代理)
# ============================================================
download_alibaba_models() {
    log_section "下载阿里系模型 (魔搭社区)"
    disable_proxy

    cd "$MODELS_DIR"

    # --- VAE 模型 ---
    log_info "下载 VAE 模型..."

    # Wan VAE (使用次数: 97+85)
    if [ ! -f "vae/wan_2.1_vae.safetensors" ]; then
        log_info "下载 wan_2.1_vae.safetensors..."
        python3 -c "
from modelscope import snapshot_download
snapshot_download('Tongyi-Wanxiang/Wan2.1-I2V-14B',
                  local_dir='./temp_wan',
                  allow_patterns=['*vae*'])
" 2>/dev/null || log_warn "Wan VAE 下载失败，请手动下载"
    fi

    # Qwen VAE (使用次数: 48)
    if [ ! -f "vae/qwen_image_vae.safetensors" ]; then
        log_info "下载 qwen_image_vae.safetensors..."
        python3 -c "
from modelscope import snapshot_download
snapshot_download('qwen/Qwen2.5-VL-7B',
                  local_dir='./temp_qwen',
                  allow_patterns=['*vae*'])
" 2>/dev/null || log_warn "Qwen VAE 下载失败，请手动下载"
    fi

    # --- 文本编码器 ---
    log_info "下载文本编码器..."

    # UMT5-XXL (使用次数: 109+61)
    if [ ! -f "text_encoders/umt5-xxl-enc-bf16.safetensors" ]; then
        log_info "下载 umt5-xxl 文本编码器..."
        python3 -c "
from modelscope import snapshot_download
snapshot_download('AI-ModelScope/umt5-xxl',
                  local_dir='text_encoders/umt5-xxl')
" 2>/dev/null || log_warn "UMT5 下载失败，请手动下载"
    fi

    # --- Wan 扩散模型 ---
    log_info "下载 Wan 扩散模型..."

    # Wan2.1 I2V 14B (使用次数: 15)
    if [ ! -f "diffusion_models/Wan2_1-I2V-14B-480P_fp8_e4m3fn.safetensors" ]; then
        log_info "下载 Wan2.1-I2V-14B..."
        python3 -c "
from modelscope import snapshot_download
snapshot_download('Tongyi-Wanxiang/Wan2.1-I2V-14B',
                  local_dir='diffusion_models/wan2.1_i2v')
" 2>/dev/null || log_warn "Wan2.1 I2V 下载失败"
    fi

    # Wan2.1 T2V 14B (使用次数: 13)
    if [ ! -f "diffusion_models/Wan2_1-T2V-14B_fp8_e4m3fn.safetensors" ]; then
        log_info "下载 Wan2.1-T2V-14B..."
        python3 -c "
from modelscope import snapshot_download
snapshot_download('Tongyi-Wanxiang/Wan2.1-T2V-14B',
                  local_dir='diffusion_models/wan2.1_t2v')
" 2>/dev/null || log_warn "Wan2.1 T2V 下载失败"
    fi

    # --- Qwen 扩散模型 ---
    log_info "下载 Qwen 模型..."

    # Qwen2.5-VL-7B (使用次数: 48)
    if [ ! -f "diffusion_models/qwen_2.5_vl_7b_fp8_scaled.safetensors" ]; then
        log_info "下载 Qwen2.5-VL-7B..."
        python3 -c "
from modelscope import snapshot_download
snapshot_download('qwen/Qwen2.5-VL-7B',
                  local_dir='diffusion_models/Qwen')
" 2>/dev/null || log_warn "Qwen2.5-VL 下载失败"
    fi

    log_info "阿里系模型下载完成"
}

# ============================================================
# HuggingFace 模型下载 (使用代理)
# ============================================================
download_huggingface_models() {
    log_section "下载 HuggingFace 模型 (需要代理)"
    enable_proxy

    cd "$MODELS_DIR"

    # --- CLIP 模型 ---
    log_info "下载 CLIP 模型..."

    # clip_l (使用次数: 126)
    if [ ! -f "clip/clip_l.safetensors" ]; then
        log_info "下载 clip_l.safetensors..."
        huggingface-cli download comfyanonymous/flux_text_encoders clip_l.safetensors \
            --local-dir clip/ 2>/dev/null || log_warn "clip_l 下载失败"
    fi

    # --- T5 文本编码器 ---
    log_info "下载 T5 文本编码器..."

    # t5xxl_fp8 (使用次数: 102)
    if [ ! -f "text_encoders/t5xxl_fp8_e4m3fn.safetensors" ]; then
        log_info "下载 t5xxl_fp8_e4m3fn.safetensors..."
        huggingface-cli download comfyanonymous/flux_text_encoders t5xxl_fp8_e4m3fn.safetensors \
            --local-dir text_encoders/ 2>/dev/null || log_warn "t5xxl 下载失败"
    fi

    # --- CLIP Vision 模型 ---
    log_info "下载 CLIP Vision 模型..."

    # sigclip_vision (使用次数: 34)
    if [ ! -f "clip_vision/sigclip_vision_patch14_384.safetensors" ]; then
        log_info "下载 sigclip_vision_patch14_384.safetensors..."
        huggingface-cli download Comfy-Org/sigclip_vision_384 sigclip_vision_patch14_384.safetensors \
            --local-dir clip_vision/ 2>/dev/null || log_warn "sigclip 下载失败"
    fi

    # clip_vision_vit_h (使用次数: 27)
    if [ ! -f "clip_vision/clip_vision_vit_h.safetensors" ]; then
        log_info "下载 clip_vision_vit_h.safetensors..."
        huggingface-cli download h94/IP-Adapter models/image_encoder/model.safetensors \
            --local-dir clip_vision/ 2>/dev/null || log_warn "clip_vision_vit_h 下载失败"
    fi

    # --- FLUX 模型 ---
    log_info "下载 FLUX 模型..."

    # flux1-dev (使用次数: 51)
    if [ ! -f "diffusion_models/FLUX/flux1-dev-fp8.safetensors" ]; then
        log_info "下载 flux1-dev-fp8.safetensors..."
        huggingface-cli download Comfy-Org/flux1-dev flux1-dev-fp8.safetensors \
            --local-dir diffusion_models/FLUX/ 2>/dev/null || log_warn "flux1-dev 下载失败"
    fi

    # flux1-kontext (使用次数: 56)
    if [ ! -f "diffusion_models/FLUX/flux1-dev-kontext_fp8_scaled.safetensors" ]; then
        log_info "下载 flux1-kontext..."
        huggingface-cli download black-forest-labs/FLUX.1-Kontext-dev \
            --local-dir diffusion_models/FLUX/kontext/ 2>/dev/null || log_warn "flux1-kontext 下载失败"
    fi

    # --- Redux 风格模型 ---
    log_info "下载 Redux 模型..."

    # flux1-redux-dev (使用次数: 24)
    if [ ! -f "style_models/flux1-redux-dev.safetensors" ]; then
        log_info "下载 flux1-redux-dev.safetensors..."
        huggingface-cli download black-forest-labs/FLUX.1-Redux-dev flux1-redux-dev.safetensors \
            --local-dir style_models/ 2>/dev/null || log_warn "flux1-redux 下载失败"
    fi

    # --- ControlNet 模型 ---
    log_info "下载 ControlNet 模型..."

    # FLUX ControlNet Union Pro (使用次数: 8)
    if [ ! -f "controlnet/FLUX/FLUX.1-dev-ControlNet-Union-Pro-v2.safetensors" ]; then
        log_info "下载 FLUX ControlNet Union Pro..."
        huggingface-cli download Shakker-Labs/FLUX.1-dev-ControlNet-Union-Pro \
            --local-dir controlnet/FLUX/ 2>/dev/null || log_warn "FLUX ControlNet 下载失败"
    fi

    # InstantID ControlNet (使用次数: 11)
    if [ ! -f "controlnet/SDXL/control_instant_id_sdxl.safetensors" ]; then
        log_info "下载 InstantID ControlNet..."
        huggingface-cli download InstantX/InstantID ControlNetModel/diffusion_pytorch_model.safetensors \
            --local-dir controlnet/SDXL/ 2>/dev/null || log_warn "InstantID ControlNet 下载失败"
    fi

    # --- Upscaler 模型 ---
    log_info "下载 Upscaler 模型..."

    # 2xNomosUni (使用次数: 17)
    if [ ! -f "upscale_models/2xNomosUni_esrgan_multijpg.pth" ]; then
        log_info "下载 2xNomosUni_esrgan_multijpg.pth..."
        huggingface-cli download Akumetsu971/SD_Anime_Futuristic_Armor 2xNomosUni_esrgan_multijpg.pth \
            --local-dir upscale_models/ 2>/dev/null || log_warn "2xNomosUni 下载失败"
    fi

    # --- VAE 模型 ---
    log_info "下载 VAE 模型..."

    # FLUX VAE (使用次数: 7)
    if [ ! -f "vae/flux2-vae.safetensors" ]; then
        log_info "下载 flux2-vae.safetensors..."
        huggingface-cli download Comfy-Org/flux2-dev split_files/vae/flux2-vae.safetensors \
            --local-dir vae/ 2>/dev/null || log_warn "flux2-vae 下载失败"
    fi

    log_info "HuggingFace 模型下载完成"
}

# ============================================================
# 显示下载菜单
# ============================================================
show_menu() {
    echo -e "${CYAN}"
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║           ComfyUI 模型下载脚本                             ║"
    echo "║                                                            ║"
    echo "║  根据模型来源自动切换代理，优化下载速度                    ║"
    echo "║  - 阿里系模型 (Wan/Qwen/UMT5) → 魔搭社区 (关闭代理)        ║"
    echo "║  - 国外模型 (FLUX/CLIP等) → HuggingFace (开启代理)         ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo ""
    echo "请选择下载选项:"
    echo "  1) 下载全部模型 (推荐)"
    echo "  2) 仅下载阿里系模型 (Wan/Qwen/UMT5) - 使用魔搭社区"
    echo "  3) 仅下载 HuggingFace 模型 (FLUX/CLIP等) - 需要代理"
    echo "  4) 仅创建目录结构"
    echo "  5) 检查已下载模型"
    echo "  0) 退出"
    echo ""
    read -p "请输入选项 (0-5): " choice
}

# ============================================================
# 检查已下载模型
# ============================================================
check_downloaded_models() {
    log_section "检查已下载模型"

    cd "$MODELS_DIR"

    echo -e "${BLUE}=== 扩散模型 ===${NC}"
    find diffusion_models -name "*.safetensors" -o -name "*.ckpt" 2>/dev/null | head -20
    echo ""

    echo -e "${BLUE}=== 文本编码器 ===${NC}"
    find text_encoders -name "*.safetensors" 2>/dev/null | head -10
    echo ""

    echo -e "${BLUE}=== VAE ===${NC}"
    find vae -name "*.safetensors" 2>/dev/null | head -10
    echo ""

    echo -e "${BLUE}=== LoRA ===${NC}"
    find loras -name "*.safetensors" 2>/dev/null | head -10
    echo ""

    echo -e "${BLUE}=== ControlNet ===${NC}"
    find controlnet -name "*.safetensors" 2>/dev/null | head -10
    echo ""

    echo -e "${BLUE}=== CLIP ===${NC}"
    find clip clip_vision -name "*.safetensors" 2>/dev/null | head -10
    echo ""

    # 统计
    total=$(find . -name "*.safetensors" -o -name "*.ckpt" -o -name "*.pth" -o -name "*.pt" 2>/dev/null | wc -l)
    size=$(du -sh . 2>/dev/null | cut -f1)

    echo -e "${GREEN}总计: $total 个模型文件, 占用空间: $size${NC}"
}

# ============================================================
# 主函数
# ============================================================
main() {
    show_menu

    case $choice in
        1)
            check_dependencies
            create_directories
            download_alibaba_models
            download_huggingface_models
            disable_proxy
            log_section "下载完成"
            check_downloaded_models
            ;;
        2)
            check_dependencies
            create_directories
            download_alibaba_models
            disable_proxy
            log_section "阿里系模型下载完成"
            ;;
        3)
            check_dependencies
            create_directories
            download_huggingface_models
            disable_proxy
            log_section "HuggingFace 模型下载完成"
            ;;
        4)
            create_directories
            log_info "目录结构创建完成"
            ;;
        5)
            check_downloaded_models
            ;;
        0)
            log_info "退出"
            exit 0
            ;;
        *)
            log_error "无效选项"
            exit 1
            ;;
    esac
}

# 运行
main
