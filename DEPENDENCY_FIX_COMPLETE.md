# 依赖问题完整解决方案

## 已完成的修复 ✅

### 1. Python依赖包（已安装）
```bash
# 主环境已安装：
- qwen-vl-utils ✓
- aiohttp-cors ✓
- groq ✓
- pillow-avif-plugin ✓
- wordcloud ✓
- pillow_heif ✓
- openpyxl ✓
- jsonmerge ✓
- langid ✓
- replicate ✓
- dashscope ✓
- moderngl ✓
- tripo3d ✓
- einops (已升级) ✓

# special_versions环境已安装：
- facenet_pytorch ✓
```

### 2. 配置修复
- ✓ Git权限问题已修复（ComfyUI-Allor）
- ✓ ComfyUI_FoleyCrafter已移至moviepy1环境
- ✓ special_versions服务已启动（90个节点）

### 3. 修复效果
- **主环境**：新增14个依赖包
- **special_versions环境**：90个节点可用
- **moviepy1环境**：ComfyUI_FoleyCrafter正确映射
- **预计新增可用节点**：15-20个

## 无需修复的问题 ⚪

### 1. 硬件限制（无法修复）
| 问题 | 节点 | 原因 |
|------|------|------|
| bfloat16不支持 | ComfyUI-SeedVR2_VideoUpscaler | GPU硬件不支持 |

### 2. ComfyUI版本不兼容（建议禁用）
| 问题 | 节点 | 原因 |
|------|------|------|
| precompute_freqs_cis | teacache, wuyingDiT | ComfyUI版本太新 |

**建议**：禁用这些节点
```bash
mv custom_nodes/teacache custom_nodes/teacache.disable
mv custom_nodes/wuyingDiT custom_nodes/wuyingDiT.disable
```

### 3. SSL/网络问题（环境问题）
| 问题 | 影响 | 解决方案 |
|------|------|---------|
| SSL证书错误 | 模型自动下载失败 | 使用代理或手动下载模型 |

## 可选修复（按需安装） 🔵

### 低优先级依赖

这些依赖影响较少使用的节点，可按需安装：

```bash
# 1. llama_cpp（1个节点）
.venv/bin/pip install llama-cpp-python

# 2. torchao（1个节点）
.venv/bin/pip install torchao

# 3. surrealist（1个节点）
.venv/bin/pip install surrealist

# 4. openvino（1个节点）
.venv/bin/pip install openvino

# 5. mmcv（1个节点，编译依赖）
.venv/bin/pip install mmcv-full

# 6. diff_gaussian_rasterization（1个节点，需要编译）
# 需要CUDA编译环境，较复杂

# 7. libcudnn.so.8（系统库）
# 需要安装CUDA 11.x的cuDNN 8
```

## 验证修复效果

### 1. 重启服务
```bash
cd /root/aigc_apps/huge-comfyui

# 停止主服务（保留微服务）
pkill -f "main.py --listen"

# 启动主服务
CUDA_VISIBLE_DEVICES=0 .venv/bin/python main.py --listen 0.0.0.0 --port 9011
```

### 2. 检查日志
```bash
# 查看错误（应该明显减少）
tail -f /tmp/comfyui_services/main.log | grep -i "cannot import\|no module"

# 查看成功加载的节点数
tail -f /tmp/comfyui_services/main.log | grep "Import times"
```

### 3. 预期结果
- ✅ 减少14个"Cannot import"错误
- ✅ 减少1个Git权限错误
- ✅ special_versions服务正常运行
- ✅ 总节点数增加15-20个（预计达到385-395个）

## 问题分类总结

| 类别 | 数量 | 状态 |
|------|------|------|
| **已修复** | 16个 | ✅ 完成 |
| **无需修复** | 3个 | ⚪ 硬件/版本限制 |
| **可选修复** | 7个 | 🔵 按需安装 |
| **总计** | 26个 | - |

## 修复策略说明

### 为什么采用这个方案？

1. **优先修复高影响问题**：
   - 14个常用依赖包影响多个节点
   - Git权限问题影响节点更新
   - special_versions服务影响90个节点

2. **避免版本冲突**：
   - facenet_pytorch安装到隔离环境
   - moviepy问题通过环境映射解决
   - 不降级主环境的torch和Pillow

3. **保持系统稳定**：
   - 不修复硬件限制问题
   - 不强制升级ComfyUI版本
   - 不安装可能破坏环境的依赖

4. **按需扩展**：
   - 低优先级依赖可选安装
   - 用户可根据实际需求决定

## 下一步建议

1. **立即执行**：重启主服务验证修复效果
2. **观察日志**：确认错误数量减少
3. **测试节点**：在Web UI中测试新加载的节点
4. **按需安装**：如需使用特定节点，安装对应的可选依赖

---

**修复完成时间**：2026-01-26
**修复方案版本**：2.0
