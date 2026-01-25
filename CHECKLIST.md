# ComfyUI 长期方案执行清单

## 📋 准备阶段（完成）

- [x] 设计完整架构
- [x] 创建高级依赖分析工具
- [x] 创建动态环境管理器
- [x] 创建监控仪表板
- [x] 编写完整文档

## 🚀 执行步骤

### 步骤 1: 安装依赖 (5 分钟)

```bash
cd /home/ubuntu/shenglin/huge_banana/ComfyUI

# 安装 Python 包
pip install tomli jinja2 packaging requests psutil fastapi uvicorn

# 验证安装
python3 -c "import tomli, jinja2; print('✅ 依赖安装成功')"
```

**检查点**: 所有包成功导入

---

### 步骤 2: 运行全面依赖分析 (10-15 分钟)

```bash
# 运行高级分析
python3 tools/advanced_dependency_analyzer.py
```

**预期输出**:
```
🔍 开始全面依赖分析...
📦 步骤 1/5: 收集节点依赖... [完成]
⚠️  步骤 2/5: 检测版本冲突... [发现 X 个冲突]
🔀 步骤 3/5: 检测互斥依赖... [发现 Y 个]
🕸️  步骤 4/5: 构建冲突关系图... [完成]
🧩 步骤 5/5: 智能环境分组... [完成]

📊 分析结果:
  • main 环境: XXX 个节点
  • 环境2: XX 个节点
  ...

✅ 完整报告: environments/comprehensive_analysis.json
```

**检查点**:
```bash
# 确认报告生成
ls -lh environments/comprehensive_analysis.json

# 查看摘要
cat environments/comprehensive_analysis.json | jq '.summary'
```

**疑难解答**:
- 如果报错缺少模块 → pip install [模块名]
- 如果节点解析失败 → 正常，继续执行
- 如果内存不足 → 增加 swap 或使用采样模式

---

### 步骤 3: 生成环境配置 (2-3 分钟)

```bash
# 生成所有配置文件
python3 tools/dynamic_environment_manager.py
```

**预期输出**:
```
🏗️  动态环境管理器
==========================================
📦 生成 requirements 文件...
  ✓ requirements_main.txt
  ✓ requirements_numpy2.txt
  ...
🐳 生成 Dockerfile...
  ✓ Dockerfile.main
  ✓ Dockerfile.numpy2.txt
  ...
📝 生成 docker-compose.yml...
  ✓ docker-compose.yml
🗺️  生成节点环境映射...
  ✓ node_environment_mapping.json
  ✓ service_endpoints.json
🚀 生成启动脚本...
  ✓ deploy_dynamic.sh

✅ 所有配置文件生成完成!
```

**检查点**:
```bash
# 确认关键文件
ls -1 docker-compose.yml \
     docker/Dockerfile.* \
     environments/node_environment_mapping.json \
     environments/requirements_*.txt

# 查看会创建多少环境
ls docker/Dockerfile.* | wc -l
```

---

### 步骤 4: 构建 Docker 镜像 (30-60 分钟)

⚠️ **重要**: 这一步最耗时，建议后台运行

```bash
# 后台构建所有镜像
nohup docker-compose build > build.log 2>&1 &

# 查看进度
tail -f build.log

# 或者逐个构建（推荐）
docker-compose build comfyui-main       # 主环境
docker-compose build numpy2-service     # NumPy 2.x
# ... 其他环境
```

**检查点**:
```bash
# 查看构建的镜像
docker images | grep comfyui

# 应该看到:
# comfyui_comfyui-main
# comfyui_numpy2-service
# ...
```

**疑难解答**:
- 构建失败 → 查看 build.log 具体错误
- 网络问题 → 使用国内镜像或代理
- 磁盘不足 → docker system prune -a

---

### 步骤 5: 启动服务 (5-10 分钟)

```bash
# 启动所有服务
docker-compose up -d

# 查看启动状态
docker-compose ps

# 查看日志
docker-compose logs -f
```

**预期输出**:
```
Creating network "comfyui_comfyui-net" ... done
Creating comfyui-main ... done
Creating comfyui-numpy2 ... done
Creating comfyui-dashboard ... done
Creating comfyui-monitoring ... done
```

**检查点**:
```bash
# 所有服务应该是 "Up" 状态
docker-compose ps

# 健康检查
curl -s http://localhost:8188 | grep -q "ComfyUI" && echo "✅ 主服务 OK"
curl -s http://localhost:8001/health | jq .status  # "ok"
curl -s http://localhost:8080 | grep -q "Dashboard" && echo "✅ 监控 OK"
```

---

### 步骤 6: 验证功能 (5 分钟)

```bash
# 运行测试脚本
python3 test_microservices.py
```

**预期输出**:
```
🧪 ComfyUI 微服务架构测试
============================================================

▶️  测试: 配置文件
  ✅ 配置文件存在: environments/node_environment_mapping.json
  ✅ 配置文件存在: environments/service_endpoints.json
  ...

▶️  测试: 主服务
  ✅ 主服务运行正常

▶️  测试: NumPy 2.x 服务
  ✅ NumPy 2.x 服务: numpy=2.x.x

============================================================
📊 测试总结
============================================================
✅ 通过: 15
❌ 失败: 0
⚠️  警告: 2

🎉 所有测试通过！系统可以使用。
```

**手动验证**:
```bash
# 1. 访问 Web UI
open http://localhost:8188

# 2. 访问监控仪表板
open http://localhost:8080

# 3. 测试工作流
# 在 ComfyUI 中加载一个包含多个节点的工作流并运行
```

---

### 步骤 7: 监控和优化 (持续)

```bash
# 查看资源使用
docker stats

# 查看环境统计
curl http://localhost:8080/api/stats | jq

# 查看性能指标
curl http://localhost:9090/api/v1/query?query=up

# 查看日志
docker-compose logs -f --tail=100
```

---

## 🎯 成功标准

完成后，你应该能够:

- ✅ 访问 ComfyUI Web UI (http://localhost:8188)
- ✅ 访问监控仪表板 (http://localhost:8080)
- ✅ 看到所有环境状态为 "healthy"
- ✅ 运行包含多个节点的工作流
- ✅ 节点自动路由到正确环境
- ✅ 无明显性能问题

---

## 📞 遇到问题？

### 快速诊断

```bash
# 一键诊断脚本
cat > diagnose.sh << 'EOF'
#!/bin/bash
echo "=== 系统诊断 ==="
echo "Docker: $(docker --version)"
echo "Docker Compose: $(docker-compose --version)"
echo ""
echo "=== 服务状态 ==="
docker-compose ps
echo ""
echo "=== 磁盘空间 ==="
df -h | grep -E '/$|/home'
echo ""
echo "=== 内存使用 ==="
free -h
echo ""
echo "=== GPU 状态 ==="
nvidia-smi || echo "无 GPU"
echo ""
echo "=== 服务健康 ==="
curl -s http://localhost:8188 > /dev/null && echo "✅ Main" || echo "❌ Main"
curl -s http://localhost:8001/health > /dev/null && echo "✅ NumPy2" || echo "❌ NumPy2"
curl -s http://localhost:8080 > /dev/null && echo "✅ Dashboard" || echo "❌ Dashboard"
EOF

chmod +x diagnose.sh
./diagnose.sh
```

### 常见问题

1. **服务启动失败**
   ```bash
   docker-compose logs [service-name]
   docker-compose restart [service-name]
   ```

2. **端口被占用**
   ```bash
   sudo lsof -i :8188
   # 修改 docker-compose.yml 中的端口映射
   ```

3. **内存不足**
   ```bash
   # 降低服务资源限制
   vim docker-compose.yml
   # 减少并发环境数
   ```

4. **节点找不到**
   ```bash
   # 检查映射
   cat environments/node_environment_mapping.json | grep -i [节点名]
   # 重新分析
   python3 tools/advanced_dependency_analyzer.py
   ```

---

## 📊 预期时间表

| 阶段 | 时间 | 可并行 |
|------|------|--------|
| 安装依赖 | 5 分钟 | ❌ |
| 依赖分析 | 10-15 分钟 | ❌ |
| 生成配置 | 2-3 分钟 | ❌ |
| 构建镜像 | 30-60 分钟 | ✅ 可后台 |
| 启动服务 | 5-10 分钟 | ❌ |
| 验证测试 | 5 分钟 | ❌ |
| **总计** | **~1-2 小时** | |

---

## 🎉 完成后

恭喜！你现在拥有:

1. **智能环境隔离** - 自动处理所有依赖冲突
2. **可视化监控** - 实时查看所有环境状态
3. **可扩展架构** - 轻松添加新节点和环境
4. **生产级稳定性** - 每个环境独立，互不影响
5. **长期可维护** - 清晰的结构和完整文档

开始使用你的 ComfyUI 吧！ 🚀

---

**下一步**: 查看 [最佳实践指南](docs/BEST_PRACTICES.md)
