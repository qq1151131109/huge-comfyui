#!/usr/bin/env python3
"""
ComfyUI 环境监控仪表板
Web 界面监控和管理所有环境
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import json
import requests
from pathlib import Path
from typing import Dict, List
import psutil
import subprocess

app = FastAPI(title="ComfyUI Environment Dashboard")

class EnvironmentMonitor:
    """环境监控器"""

    def __init__(self, config_dir: str):
        self.config_dir = Path(config_dir)
        self.load_config()

    def load_config(self):
        """加载配置"""
        # 加载节点映射
        mapping_file = self.config_dir / "node_environment_mapping.json"
        if mapping_file.exists():
            with open(mapping_file, 'r') as f:
                self.node_mapping = json.load(f)
        else:
            self.node_mapping = {}

        # 加载服务端点
        endpoints_file = self.config_dir / "service_endpoints.json"
        if endpoints_file.exists():
            with open(endpoints_file, 'r') as f:
                self.endpoints = json.load(f)
        else:
            self.endpoints = {}

    def get_service_status(self, env_name: str) -> Dict:
        """获取服务状态"""
        endpoint = self.endpoints.get(env_name)

        if endpoint == "local":
            return {
                "status": "running",
                "type": "local",
                "message": "Main environment (local)"
            }

        try:
            response = requests.get(f"{endpoint}/health", timeout=5)
            if response.status_code == 200:
                data = response.json()
                return {
                    "status": "healthy",
                    "type": "service",
                    "endpoint": endpoint,
                    "details": data
                }
            else:
                return {
                    "status": "unhealthy",
                    "type": "service",
                    "endpoint": endpoint,
                    "message": f"HTTP {response.status_code}"
                }
        except requests.exceptions.ConnectionError:
            return {
                "status": "offline",
                "type": "service",
                "endpoint": endpoint,
                "message": "Service not reachable"
            }
        except Exception as e:
            return {
                "status": "error",
                "type": "service",
                "endpoint": endpoint,
                "message": str(e)
            }

    def get_all_statuses(self) -> Dict:
        """获取所有环境状态"""
        statuses = {}
        for env_name in self.node_mapping.keys():
            statuses[env_name] = self.get_service_status(env_name)
        return statuses

    def get_system_resources(self) -> Dict:
        """获取系统资源使用情况"""
        return {
            "cpu_percent": psutil.cpu_percent(interval=1),
            "memory_percent": psutil.virtual_memory().percent,
            "disk_percent": psutil.disk_usage('/').percent,
            "gpu_available": self.check_gpu_available()
        }

    def check_gpu_available(self) -> bool:
        """检查 GPU 是否可用"""
        try:
            result = subprocess.run(['nvidia-smi'], capture_output=True)
            return result.returncode == 0
        except:
            return False

    def get_environment_stats(self) -> Dict:
        """获取环境统计信息"""
        stats = {}

        for env_name, nodes in self.node_mapping.items():
            stats[env_name] = {
                "node_count": len(nodes),
                "status": self.get_service_status(env_name),
                "nodes": nodes[:10]  # 只返回前10个节点
            }

        return stats

monitor = EnvironmentMonitor("/app/environments")

@app.get("/", response_class=HTMLResponse)
async def dashboard():
    """主仪表板页面"""
    html = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ComfyUI 环境监控</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: #f5f5f5;
            padding: 20px;
        }
        .container { max-width: 1400px; margin: 0 auto; }
        h1 {
            color: #333;
            margin-bottom: 30px;
            font-size: 32px;
        }
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .card {
            background: white;
            border-radius: 12px;
            padding: 25px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.08);
        }
        .card h2 {
            font-size: 18px;
            color: #333;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .status-badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 600;
        }
        .status-healthy { background: #d4edda; color: #155724; }
        .status-offline { background: #f8d7da; color: #721c24; }
        .status-running { background: #cce5ff; color: #004085; }
        .stat-row {
            display: flex;
            justify-content: space-between;
            padding: 12px 0;
            border-bottom: 1px solid #eee;
        }
        .stat-row:last-child { border-bottom: none; }
        .stat-label { color: #666; }
        .stat-value { font-weight: 600; color: #333; }
        .progress-bar {
            height: 8px;
            background: #e0e0e0;
            border-radius: 4px;
            overflow: hidden;
            margin-top: 10px;
        }
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #4CAF50, #8BC34A);
            transition: width 0.3s;
        }
        .refresh-btn {
            background: #007bff;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 14px;
            margin-bottom: 20px;
        }
        .refresh-btn:hover { background: #0056b3; }
        .node-list {
            max-height: 200px;
            overflow-y: auto;
            margin-top: 10px;
        }
        .node-item {
            padding: 8px;
            background: #f8f9fa;
            margin-bottom: 5px;
            border-radius: 4px;
            font-size: 13px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎨 ComfyUI 环境监控仪表板</h1>

        <button class="refresh-btn" onclick="location.reload()">🔄 刷新</button>

        <div class="grid" id="environments"></div>

        <div class="card">
            <h2>💻 系统资源</h2>
            <div id="system-resources"></div>
        </div>
    </div>

    <script>
        async function loadData() {
            // 加载环境状态
            const statsResponse = await fetch('/api/stats');
            const stats = await statsResponse.json();

            const envGrid = document.getElementById('environments');
            envGrid.innerHTML = '';

            for (const [envName, envData] of Object.entries(stats)) {
                const card = document.createElement('div');
                card.className = 'card';

                const statusClass = envData.status.status === 'healthy' ? 'status-healthy' :
                                  envData.status.status === 'running' ? 'status-running' : 'status-offline';

                card.innerHTML = `
                    <h2>
                        🌐 ${envName}
                        <span class="status-badge ${statusClass}">${envData.status.status}</span>
                    </h2>
                    <div class="stat-row">
                        <span class="stat-label">节点数量</span>
                        <span class="stat-value">${envData.node_count}</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">类型</span>
                        <span class="stat-value">${envData.status.type}</span>
                    </div>
                    ${envData.status.endpoint ? `
                    <div class="stat-row">
                        <span class="stat-label">端点</span>
                        <span class="stat-value">${envData.status.endpoint}</span>
                    </div>
                    ` : ''}
                    <div class="node-list">
                        ${envData.nodes.slice(0, 5).map(node =>
                            `<div class="node-item">${node}</div>`
                        ).join('')}
                        ${envData.nodes.length > 5 ? `<div class="node-item">... 还有 ${envData.nodes.length - 5} 个节点</div>` : ''}
                    </div>
                `;

                envGrid.appendChild(card);
            }

            // 加载系统资源
            const resourceResponse = await fetch('/api/resources');
            const resources = await resourceResponse.json();

            const resourceDiv = document.getElementById('system-resources');
            resourceDiv.innerHTML = `
                <div class="stat-row">
                    <span class="stat-label">CPU 使用率</span>
                    <span class="stat-value">${resources.cpu_percent.toFixed(1)}%</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: ${resources.cpu_percent}%"></div>
                </div>
                <div class="stat-row">
                    <span class="stat-label">内存使用率</span>
                    <span class="stat-value">${resources.memory_percent.toFixed(1)}%</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: ${resources.memory_percent}%"></div>
                </div>
                <div class="stat-row">
                    <span class="stat-label">磁盘使用率</span>
                    <span class="stat-value">${resources.disk_percent.toFixed(1)}%</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: ${resources.disk_percent}%"></div>
                </div>
                <div class="stat-row">
                    <span class="stat-label">GPU 状态</span>
                    <span class="stat-value">${resources.gpu_available ? '✅ 可用' : '❌ 不可用'}</span>
                </div>
            `;
        }

        // 页面加载时获取数据
        loadData();

        // 自动刷新（每30秒）
        setInterval(loadData, 30000);
    </script>
</body>
</html>
    '''
    return HTMLResponse(content=html)

@app.get("/api/stats")
async def get_stats():
    """获取环境统计API"""
    return monitor.get_environment_stats()

@app.get("/api/resources")
async def get_resources():
    """获取系统资源API"""
    return monitor.get_system_resources()

@app.get("/api/health")
async def health():
    """健康检查"""
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
