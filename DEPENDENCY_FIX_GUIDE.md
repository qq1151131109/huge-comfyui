# ComfyUI 微服务架构依赖修复指南

## 问题分析

根据启动日志，共发现以下问题：

### 1. 缺少Python依赖包（14个）

| 优先级 | 包名 | 影响的节点 | 建议安装环境 |
|-------|------|-----------|------------|
| 高 | wordcloud | ComfyUI-DataSet, ComfyUI_WordCloud | 主环境 |
| 高 | pillow_heif | ComfyUI-ShellAgent-Plugin | 主环境 |
| 高 | openpyxl | ComfyUI_StringOps | 主环境 |
| 高 | facenet_pytorch | ComfyUI_PuLID_Flux_ll | 主环境 |
| 高 | jsonmerge | ComfyUI_Diffree | 主环境 |
| 高 | langid | ComfyUI_ASR | 主环境 |
| 中 | replicate | Node_Fun_ComfyUI | 主环境 |
| 中 | dashscope | ComfyUI_JR_DreamID-V | 主环境 |
| 中 | moderngl | comfyui_glslnodes | 主环境 |
| 中 | tripo3d | ComfyUI-Tripo | 主环境 |
| 低 | moviepy | ComfyUI_FoleyCrafter | moviepy1环境 |
| 低 | surrealist | comfyui-tensorops | 主环境 |
| 低 | torchao | ComfyUI-Lightning | 主环境 |

### 2. 版本兼容性问题（3个）

| 问题 | 节点 | 解决方案 |
|------|------|---------|
| einops版本太旧 | ComfyUI-MelBandRoFormer | 升级einops: `pip install -U einops` |
| ComfyUI版本不兼容 | ComfyUI-TeaCache | 等待节点更新或禁用该节点 |
| GPU不支持bfloat16 | ComfyUI-SeedVR2_VideoUpscaler | 硬件限制，无法修复 |

### 3. 其他问题（5个）

| 问题 | 解决方案 |
|------|---------|
| Git权限问题 | `git config --global --add safe.directory <path>` |
| 缺少模型文件 | 需要手动下载模型 |
| SSL下载错误 | 配置代理或手动下载 |
| 文件缺失 | 重新安装节点或修复文件 |

## 修复方案

### 方案1：快速修复（推荐）

使用自动化脚本修复主环境的常用依赖：

```bash
cd /root/aigc_apps/huge-comfyui
./fix_dependencies.sh
# 选择 1) 主环境 (.venv) - 安装通用依赖
```

这将在主环境中安装以下依赖：
- wordcloud
- pillow_heif
- openpyxl
- facenet_pytorch
- jsonmerge
- langid
- replicate
- dashscope
- moderngl
- tripo3d

### 方案2：完整修复

修复所有环境的依赖：

```bash
cd /root/aigc_apps/huge-comfyui
./fix_dependencies.sh
# 选择 2) 所有环境 - 完整修复
```

### 方案3：手动修复

#### 3.1 修复主环境

```bash
cd /root/aigc_apps/huge-comfyui

# 安装高优先级依赖
.venv/bin/pip install wordcloud pillow_heif openpyxl facenet_pytorch jsonmerge langid

# 安装中优先级依赖（可选）
.venv/bin/pip install replicate dashscope moderngl tripo3d

# 升级einops（修复版本问题）
.venv/bin/pip install -U einops
```

#### 3.2 修复moviepy1环境

```bash
# moviepy 1.0.3已经安装，但可能需要额外依赖
.venv_moviepy1/bin/pip install imageio imageio-ffmpeg
```

#### 3.3 修复Git权限问题

```bash
git config --global --add safe.directory /root/aigc_apps/huge-comfyui/custom_nodes/ComfyUI-Allor
```

#### 3.4 修复SAM2依赖（可选）

```bash
# 如果需要Impact Pack的SAM2功能
.venv/bin/pip install git+https://github.com/facebookresearch/sam2
```

## 环境分配策略

### 主环境 (.venv)
**用途**: 运行大部分节点（约370+个）
**NumPy版本**: 1.26.4
**建议安装**: 所有通用依赖

### numpy2环境 (.venv_numpy2)
**用途**: 需要NumPy 2.x的节点
**NumPy版本**: 2.4.1
**建议安装**: wordcloud, pillow_heif（如果这些节点需要NumPy 2.x）

### transformers_old环境 (.venv_transformers_old)
**用途**: 需要旧版transformers的节点（3个）
**transformers版本**: 4.40.1
**建议安装**: jsonmerge, langid（如果这些节点需要旧版transformers）

### moviepy1环境 (.venv_moviepy1)
**用途**: 需要moviepy 1.x的节点
**moviepy版本**: 1.0.3
**建议安装**: moviepy相关依赖

### special_versions环境 (.venv_special_versions)
**用途**: 特殊版本依赖节点（46个）
**建议安装**: facenet_pytorch, moderngl

## 验证修复

### 1. 重启服务

```bash
cd /root/aigc_apps/huge-comfyui
./scripts/stop_services.sh
./scripts/start_services.sh
```

### 2. 查看日志

```bash
# 查看主服务日志
tail -f /tmp/comfyui_services/main.log

# 查找错误
grep -i "error\|cannot import" /tmp/comfyui_services/main.log
```

### 3. 检查节点加载

启动后，在Web UI中检查节点是否可用。

## 常见问题

### Q1: 安装依赖时出现网络错误？

A: 使用代理或阿里云镜像：
```bash
.venv/bin/pip install <package> -i https://mirrors.aliyun.com/pypi/simple/
```

### Q2: 某些依赖安装失败？

A: 可能需要系统库支持，例如：
```bash
# 对于moderngl
apt-get install libgl1-mesa-glx

# 对于某些音频库
apt-get install libportaudio2
```

### Q3: 安装后节点仍然无法加载？

A: 检查：
1. 依赖是否安装到正确的环境
2. 是否需要重启服务
3. 是否有其他依赖冲突

### Q4: 是否需要安装所有依赖？

A: 不需要。根据实际使用的节点选择性安装：
- 如果不使用某个节点，可以忽略其依赖
- 优先安装高优先级依赖
- 低优先级依赖按需安装

## 性能影响

安装这些依赖对性能的影响：
- **启动时间**: 增加约5-10秒（需要加载更多模块）
- **内存占用**: 增加约100-200MB
- **运行性能**: 无明显影响

## 维护建议

1. **定期更新**: 每月检查一次依赖更新
2. **按需安装**: 只安装实际使用的节点的依赖
3. **环境隔离**: 保持各环境的独立性，避免交叉污染
4. **备份配置**: 在修改前备份虚拟环境

## 总结

- **必须修复**: Git权限问题
- **建议修复**: 高优先级依赖（6个）
- **可选修复**: 中低优先级依赖（8个）
- **无需修复**: 硬件限制问题、版本不兼容问题

修复后，预计可以额外加载10-15个节点，总节点数达到380-390个。

---

**版本**: 1.0.0
**最后更新**: 2026-01-26
