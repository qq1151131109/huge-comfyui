# ComfyUI 节点管理实施指南

> 本文档用于规范 ComfyUI 自定义节点的安装、管理、冲突解决和回滚流程。

## 目录结构

```
ComfyUI/
├── custom_nodes/              # 自定义节点目录 (已在 .gitignore 中)
├── node_management/           # 节点管理目录
│   ├── NODE_MANAGEMENT_GUIDE.md   # 本文档
│   ├── NODES_REGISTRY.md          # 节点注册表（安装记录）
│   ├── CONFLICT_LOG.md            # 冲突解决日志
│   ├── env_snapshots/             # 环境快照目录
│   │   └── *.txt                  # pip freeze 快照文件
│   ├── scripts/                   # 管理脚本
│   │   ├── snapshot.sh            # 创建环境快照
│   │   ├── rollback.sh            # 回滚环境
│   │   └── install_node.sh        # 安装节点
│   └── logs/                      # 操作日志
│       └── *.log                  # 安装/操作日志
└── sl_pip_freeze_requirements.txt # 基准环境快照
```

---

## 一、Git 仓库与分支策略

### 1.0 远程仓库配置

本项目配置了两个远程仓库：

| 远程名称 | 仓库地址 | 用途 |
|---------|---------|------|
| `origin` | https://github.com/qq1151131109/huge-comfyui.git | 你的个人仓库，推送代码到这里 |
| `upstream` | https://github.com/Comfy-Org/ComfyUI.git | ComfyUI 官方仓库，用于同步上游更新 |

```bash
# 查看远程仓库配置
git remote -v

# 从上游拉取更新
git fetch upstream

# 推送到你的仓库
git push origin <分支名>
```

### 1.1 分支命名规范

| 分支类型 | 命名格式 | 用途 |
|---------|---------|------|
| 主分支 | `master` | 保持与上游同步，稳定版本 |
| 节点开发分支 | `nodes/stable` | 稳定的节点组合环境 |
| 节点测试分支 | `nodes/test-<节点名>` | 测试单个节点 |
| 环境快照分支 | `env/snapshot-<日期>` | 保存特定环境状态 |

### 1.2 初始化分支

```bash
# 创建节点稳定分支（基于当前 master）
git checkout -b nodes/stable

# 以后所有节点相关操作都在这个分支或其子分支进行
```

### 1.3 分支工作流

```
master (上游同步)
    │
    └── nodes/stable (稳定节点环境)
            │
            ├── nodes/test-comfyui-manager    (测试节点A)
            ├── nodes/test-controlnet-aux     (测试节点B)
            └── ...
```

---

## 二、环境快照管理

### 2.1 快照命名规范

```
<日期>_<时间>_<操作类型>_<描述>.txt

示例：
20240207_143000_before_install_comfyui-manager.txt
20240207_150000_after_install_comfyui-manager.txt
20240207_160000_conflict_resolved_torch-version.txt
```

### 2.2 创建快照

```bash
# 使用脚本（推荐）
./node_management/scripts/snapshot.sh "before_install_xxx"

# 或手动
pip freeze > node_management/env_snapshots/$(date +%Y%m%d_%H%M%S)_<描述>.txt
```

### 2.3 快照时机

**必须创建快照的场景：**
- 安装新节点之前
- 安装新节点之后（成功时）
- 解决依赖冲突之后
- 升级/降级任何包之前
- 回滚操作之前

---

## 三、节点安装标准流程

### 3.1 完整安装流程

```bash
# ========== 第1步：准备工作 ==========
# 激活虚拟环境
source /data/shenglin/ComfyUI/venv/bin/activate

# 切换到测试分支
git checkout nodes/stable
git checkout -b nodes/test-<节点名>

# ========== 第2步：创建安装前快照 ==========
./node_management/scripts/snapshot.sh "before_install_<节点名>"

# ========== 第3步：安装节点 ==========
cd custom_nodes
git clone <节点仓库URL>
cd <节点目录>

# 查看依赖要求（先不安装，只查看）
cat requirements.txt

# ========== 第4步：分析依赖冲突 ==========
# 检查是否有潜在冲突
pip install -r requirements.txt --dry-run 2>&1 | tee /tmp/install_preview.log

# ========== 第5步：安装依赖 ==========
# 如果没有冲突，正式安装
pip install -r requirements.txt 2>&1 | tee ../../node_management/logs/$(date +%Y%m%d)_install_<节点名>.log

# ========== 第6步：测试验证 ==========
cd ../..
python main.py --quick-test-for-ci  # 或启动 ComfyUI 手动测试

# ========== 第7步：记录结果 ==========
# 创建安装后快照
./node_management/scripts/snapshot.sh "after_install_<节点名>"

# 更新节点注册表
# 编辑 node_management/NODES_REGISTRY.md

# ========== 第8步：Git 提交 ==========
# 如果测试成功
git add node_management/
git commit -m "feat(nodes): add <节点名>

- 安装版本: <版本号>
- 依赖变更: <简要说明>
- 测试状态: 通过"

# 合并到稳定分支
git checkout nodes/stable
git merge nodes/test-<节点名>
git branch -d nodes/test-<节点名>
```

### 3.2 快速安装（低风险节点）

对于已知兼容性好的节点，可以使用简化流程：

```bash
./node_management/scripts/install_node.sh <节点仓库URL> <节点名>
```

---

## 四、冲突处理流程

### 4.1 常见冲突类型及解决方案

#### 类型1：版本范围冲突

```
ERROR: pip's dependency resolver does not currently take into account
all the packages that are installed. Package A requires torch>=2.0,
but you have torch 1.13.1 which is incompatible.
```

**解决方案：**
```bash
# 1. 查看依赖树
pip install pipdeptree
pipdeptree -p torch

# 2. 找到兼容版本
pip index versions torch

# 3. 安装兼容版本
pip install torch==<兼容版本>
```

#### 类型2：包冲突

```
ERROR: Cannot install A and B because these package versions have
conflicting dependencies.
```

**解决方案：**
```bash
# 1. 分析冲突
pip install A B --dry-run 2>&1 | grep -i conflict

# 2. 尝试找到兼容版本组合
pip install "A>=x.x,<y.y" "B>=a.a,<b.b"

# 3. 如果无法解决，记录到 CONFLICT_LOG.md，考虑放弃其中一个节点
```

#### 类型3：Python 版本不兼容

**解决方案：**
- 检查节点是否有更新版本支持 Python 3.12
- 考虑使用 fork 版本
- 记录为不兼容节点

### 4.2 冲突记录模板

在 `CONFLICT_LOG.md` 中记录：

```markdown
## [日期] 节点A vs 节点B 冲突

### 冲突描述
- 节点A 要求: torch>=2.1
- 节点B 要求: torch<2.0

### 解决方案
选择方案X：安装 torch==2.0.1，节点B 使用 fork 版本

### 影响
- 节点A: 正常工作
- 节点B: 部分功能受限

### 相关快照
- 冲突前: 20240207_143000_before_xxx.txt
- 解决后: 20240207_160000_conflict_resolved_xxx.txt
```

---

## 五、回滚流程

### 5.1 回滚到指定快照

```bash
# 使用脚本
./node_management/scripts/rollback.sh <快照文件名>

# 或手动
pip install -r node_management/env_snapshots/<快照文件>.txt --force-reinstall
```

### 5.2 回滚节点安装

```bash
# 1. 回滚 pip 环境
./node_management/scripts/rollback.sh <安装前快照>

# 2. 删除节点目录
rm -rf custom_nodes/<节点目录>

# 3. Git 回滚（如果已提交）
git checkout nodes/stable
git branch -D nodes/test-<节点名>  # 删除测试分支
```

### 5.3 紧急回滚（环境完全损坏）

```bash
# 回滚到基准环境
pip install -r sl_pip_freeze_requirements.txt --force-reinstall

# 或者重建虚拟环境
rm -rf venv
python -m venv venv
source venv/bin/activate
pip install -r sl_pip_freeze_requirements.txt
```

---

## 六、日常维护

### 6.1 定期任务

| 任务 | 频率 | 命令 |
|------|------|------|
| 同步上游 | 每周 | `git fetch upstream && git merge upstream/master` (在 master 分支) |
| 清理旧快照 | 每月 | 保留最近 30 天的快照 |
| 检查节点更新 | 每周 | 查看各节点仓库的更新 |
| 验证环境一致性 | 每次启动前 | `pip check` |

### 6.2 环境健康检查

```bash
# 检查依赖冲突
pip check

# 查看依赖树
pipdeptree --warn silence

# 检查过时的包
pip list --outdated
```

### 6.3 同步上游 ComfyUI

```bash
# 1. 切换到 master 分支
git checkout master

# 2. 拉取上游更新
git fetch upstream
git merge upstream/master

# 3. 推送到你的仓库
git push origin master

# 4. 切换回节点分支并 rebase
git checkout nodes/stable
git rebase master

# 4. 如果有冲突，解决后继续
git rebase --continue

# 5. 测试环境是否正常
python main.py --quick-test-for-ci
```

---

## 七、常用命令速查

### 环境管理
```bash
# 创建快照
./node_management/scripts/snapshot.sh "<描述>"

# 回滚环境
./node_management/scripts/rollback.sh <快照文件>

# 查看依赖树
pipdeptree -p <包名>

# 检查环境健康
pip check
```

### Git 操作
```bash
# 创建节点测试分支
git checkout -b nodes/test-<节点名>

# 查看分支
git branch -a | grep nodes

# 合并到稳定分支
git checkout nodes/stable && git merge nodes/test-<节点名>

# 删除测试分支
git branch -d nodes/test-<节点名>
```

### 节点管理
```bash
# 安装节点
./node_management/scripts/install_node.sh <URL> <名称>

# 列出已安装节点
ls -la custom_nodes/

# 删除节点
rm -rf custom_nodes/<节点目录>
```

---

## 八、附录

### A. 推荐的节点安装顺序

建议按以下顺序安装节点，以减少冲突：

1. **ComfyUI-Manager** - 节点管理器（优先安装）
2. **基础工具节点** - 如 ComfyUI-Impact-Pack
3. **模型相关节点** - 如 ControlNet、IPAdapter
4. **特定功能节点** - 根据需求安装

### B. 已知问题节点

| 节点 | 问题 | 解决方案 |
|------|------|---------|
| (待记录) | | |

### C. 相关资源

- ComfyUI 官方仓库: https://github.com/comfyanonymous/ComfyUI
- ComfyUI-Manager: https://github.com/ltdrdata/ComfyUI-Manager
- 节点列表: https://github.com/WASasquatch/comfyui-plugins
