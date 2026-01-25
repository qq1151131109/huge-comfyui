# ComfyUI 模型下载指南

本指南帮助你快速下载工作流所需的模型，根据模型来源自动选择最快的下载方式。

## 快速开始

```bash
cd /mnt/shenglin/huge_banana/ComfyUI
./scripts/download_models.sh
```

## 下载策略

### 核心原则

| 模型来源 | 代理设置 | 下载源 | 预期速度 |
|----------|----------|--------|----------|
| 阿里系 (Wan/Qwen/UMT5) | `proxy-off` | 魔搭社区 | 10-50 MB/s |
| 国外 (FLUX/CLIP等) | `proxy-on` | HuggingFace | ~12 MB/s |

### 阿里系模型 → 魔搭社区 (关闭代理)

这些模型在魔搭社区有官方镜像，国内直连更快：

```bash
proxy-off  # 关闭代理

# 使用 modelscope 下载
pip install modelscope
python -c "from modelscope import snapshot_download; snapshot_download('模型ID')"
```

**可用模型:**

| 模型 | 魔搭地址 | 使用频率 |
|------|----------|----------|
| Wan2.1 系列 | [Tongyi-Wanxiang](https://modelscope.cn/organization/Tongyi-Wanxiang) | 高 |
| Wan2.2 系列 | [Tongyi-Wanxiang](https://modelscope.cn/organization/Tongyi-Wanxiang) | 高 |
| Qwen 系列 | [qwen](https://modelscope.cn/organization/qwen) | 高 |
| UMT5-XXL | [AI-ModelScope/umt5-xxl](https://modelscope.cn/models/AI-ModelScope/umt5-xxl) | 高 |

### 国外模型 → HuggingFace (开启代理)

```bash
proxy-on  # 开启代理

# 使用 huggingface-cli 下载
pip install -U huggingface_hub
huggingface-cli download 模型ID --local-dir 目标目录
```

**可用模型:**

| 模型 | HuggingFace 地址 | 使用频率 |
|------|------------------|----------|
| FLUX.1-dev | [black-forest-labs/FLUX.1-dev](https://huggingface.co/black-forest-labs/FLUX.1-dev) | 高 |
| FLUX.1-Kontext | [black-forest-labs/FLUX.1-Kontext-dev](https://huggingface.co/black-forest-labs/FLUX.1-Kontext-dev) | 高 |
| T5-XXL | [comfyanonymous/flux_text_encoders](https://huggingface.co/comfyanonymous/flux_text_encoders) | 高 |
| CLIP | [comfyanonymous/flux_text_encoders](https://huggingface.co/comfyanonymous/flux_text_encoders) | 高 |
| SigCLIP | [Comfy-Org/sigclip_vision_384](https://huggingface.co/Comfy-Org/sigclip_vision_384) | 中 |

---

## 高频模型下载命令

### 1. 文本编码器 (models/text_encoders)

```bash
# UMT5-XXL (阿里系，关闭代理) - 使用次数: 170+
proxy-off
python3 -c "
from modelscope import snapshot_download
snapshot_download('AI-ModelScope/umt5-xxl', local_dir='models/text_encoders/umt5-xxl')
"

# T5-XXL FP8 (HuggingFace，开启代理) - 使用次数: 102
proxy-on
huggingface-cli download comfyanonymous/flux_text_encoders t5xxl_fp8_e4m3fn.safetensors \
    --local-dir models/text_encoders/
```

### 2. VAE 模型 (models/vae)

```bash
# Wan VAE (阿里系) - 使用次数: 182
proxy-off
python3 -c "
from modelscope import snapshot_download
snapshot_download('Tongyi-Wanxiang/Wan2.1-I2V-14B',
                  local_dir='models/vae/wan',
                  allow_patterns=['*vae*'])
"

# Qwen VAE (阿里系) - 使用次数: 48
python3 -c "
from modelscope import snapshot_download
snapshot_download('qwen/Qwen2.5-VL-7B',
                  local_dir='models/vae/qwen',
                  allow_patterns=['*vae*'])
"

# FLUX VAE (HuggingFace) - 使用次数: 7
proxy-on
huggingface-cli download Comfy-Org/flux2-dev split_files/vae/flux2-vae.safetensors \
    --local-dir models/vae/
```

### 3. CLIP 模型 (models/clip, models/clip_vision)

```bash
proxy-on

# clip_l - 使用次数: 126
huggingface-cli download comfyanonymous/flux_text_encoders clip_l.safetensors \
    --local-dir models/clip/

# SigCLIP Vision - 使用次数: 34
huggingface-cli download Comfy-Org/sigclip_vision_384 sigclip_vision_patch14_384.safetensors \
    --local-dir models/clip_vision/

# CLIP Vision ViT-H - 使用次数: 27
huggingface-cli download h94/IP-Adapter models/image_encoder/model.safetensors \
    --local-dir models/clip_vision/
```

### 4. FLUX 扩散模型 (models/diffusion_models/FLUX)

```bash
proxy-on

# FLUX.1-dev FP8 - 使用次数: 51
huggingface-cli download Comfy-Org/flux1-dev flux1-dev-fp8.safetensors \
    --local-dir models/diffusion_models/FLUX/

# FLUX.1-Kontext - 使用次数: 56
huggingface-cli download black-forest-labs/FLUX.1-Kontext-dev \
    --local-dir models/diffusion_models/FLUX/kontext/

# FLUX.1-Fill - 使用次数: 11
huggingface-cli download black-forest-labs/FLUX.1-Fill-dev \
    --local-dir models/diffusion_models/FLUX/fill/

# FLUX Redux - 使用次数: 24
huggingface-cli download black-forest-labs/FLUX.1-Redux-dev flux1-redux-dev.safetensors \
    --local-dir models/style_models/
```

### 5. Wan 扩散模型 (models/diffusion_models)

```bash
proxy-off

# Wan2.1 I2V 14B - 使用次数: 15
python3 -c "
from modelscope import snapshot_download
snapshot_download('Tongyi-Wanxiang/Wan2.1-I2V-14B',
                  local_dir='models/diffusion_models/wan2.1')
"

# Wan2.1 T2V 14B - 使用次数: 13
python3 -c "
from modelscope import snapshot_download
snapshot_download('Tongyi-Wanxiang/Wan2.1-T2V-14B',
                  local_dir='models/diffusion_models/wan2.1')
"

# Wan2.2 系列 - 需要从 HuggingFace 下载 (社区转换版本)
proxy-on
huggingface-cli download Comfy-Org/Wan_2.2_ComfyUI_repackaged \
    --local-dir models/diffusion_models/WAN2.2/
```

### 6. Qwen 扩散模型 (models/diffusion_models/Qwen)

```bash
proxy-off

# Qwen2.5-VL-7B - 使用次数: 48
python3 -c "
from modelscope import snapshot_download
snapshot_download('qwen/Qwen2.5-VL-7B',
                  local_dir='models/diffusion_models/Qwen')
"

# Qwen-Image-Edit - 使用次数: 10
python3 -c "
from modelscope import snapshot_download
snapshot_download('qwen/Qwen-Image-Edit',
                  local_dir='models/diffusion_models/Qwen')
"
```

### 7. ControlNet 模型 (models/controlnet)

```bash
proxy-on

# FLUX ControlNet Union Pro - 使用次数: 8
huggingface-cli download Shakker-Labs/FLUX.1-dev-ControlNet-Union-Pro \
    --local-dir models/controlnet/FLUX/

# InstantID ControlNet - 使用次数: 11
huggingface-cli download InstantX/InstantID \
    --local-dir models/controlnet/SDXL/instantid/
```

### 8. Upscaler 模型 (models/upscale_models)

```bash
proxy-on

# 2xNomosUni - 使用次数: 17
huggingface-cli download Akumetsu971/SD_Anime_Futuristic_Armor 2xNomosUni_esrgan_multijpg.pth \
    --local-dir models/upscale_models/

# 4x-UltraSharp - 使用次数: 5
# 从 https://openmodeldb.info/ 下载
```

---

## 目录结构

```
ComfyUI/models/
├── diffusion_models/          # 扩散模型
│   ├── FLUX/                  # FLUX 系列
│   ├── WAN2.2/                # Wan2.2 系列
│   ├── Qwen/                  # Qwen 系列
│   ├── wan2.1/                # Wan2.1 系列
│   ├── FusionX/               # FusionX 系列
│   ├── remix/                 # Remix 系列
│   └── lightx2v/              # LightX2V 系列
├── text_encoders/             # 文本编码器
│   ├── t5xxl_fp8_e4m3fn.safetensors
│   ├── umt5-xxl-enc-bf16.safetensors
│   └── ...
├── vae/                       # VAE 模型
│   ├── wan_2.1_vae.safetensors
│   ├── qwen_image_vae.safetensors
│   └── ...
├── loras/                     # LoRA 模型
│   ├── 万相特效lora/
│   ├── lightx2v/
│   └── ...
├── controlnet/                # ControlNet 模型
│   ├── FLUX/
│   ├── SDXL/
│   ├── SD1.5/
│   └── qwen/
├── clip/                      # CLIP 文本模型
├── clip_vision/               # CLIP 视觉模型
├── ipadapter/                 # IPAdapter 模型
├── upscale_models/            # 放大模型
├── style_models/              # 风格模型 (Redux 等)
└── checkpoints/               # 完整检查点
```

---

## 常见问题

### Q: 下载速度很慢怎么办？

1. **阿里系模型**: 确保关闭代理 (`proxy-off`)
2. **国外模型**: 确保开启代理 (`proxy-on`)
3. **检查代理状态**: `echo $HTTP_PROXY`

### Q: 模型下载到哪个目录？

参考上面的目录结构，或查看 `docs/MODELS_LIST.md` 中每个模型的 `directory` 字段。

### Q: 如何验证模型是否下载成功？

```bash
# 检查已下载模型
./scripts/download_models.sh
# 选择 5) 检查已下载模型
```

### Q: 魔搭社区没有某个模型怎么办？

1. 搜索 HuggingFace 镜像: https://hf-mirror.com/
2. 使用代理从 HuggingFace 官方下载
3. 搜索 Civitai: https://civitai.com/

---

## 模型来源汇总

| 来源 | 网址 | 适用模型 | 代理 |
|------|------|----------|------|
| 魔搭社区 | https://modelscope.cn | Wan, Qwen, UMT5 | 关闭 |
| HuggingFace | https://huggingface.co | FLUX, CLIP, T5 | 开启 |
| HF 镜像 | https://hf-mirror.com | 同 HuggingFace | 关闭 |
| Civitai | https://civitai.com | LoRA, Checkpoint | 开启 |
| OpenModelDB | https://openmodeldb.info | Upscaler | 开启 |

---

**生成时间**: 2025-01-25
