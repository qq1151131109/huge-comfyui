#!/usr/bin/env python3
"""
ComfyUI 节点依赖分析工具
自动分析每个节点的依赖需求，分配到不同环境
"""

import os
import sys
import json
import importlib.util
import ast
from pathlib import Path
from typing import Dict, List, Set
from collections import defaultdict

class NodeDependencyAnalyzer:
    def __init__(self, custom_nodes_dir: str):
        self.custom_nodes_dir = Path(custom_nodes_dir)
        self.node_groups = {
            "main": [],      # numpy 1.x 主环境
            "numpy2": [],    # numpy 2.x 环境
            "legacy": [],    # 老旧依赖环境
            "special": {},   # 特殊环境（需要单独配置）
        }
        self.analysis_results = []

    def analyze_all_nodes(self):
        """分析所有节点目录"""
        print("🔍 开始分析节点依赖...")

        for node_dir in self.custom_nodes_dir.iterdir():
            if not node_dir.is_dir():
                continue

            if node_dir.name.startswith('.') or node_dir.name == '__pycache__':
                continue

            result = self.analyze_node(node_dir)
            self.analysis_results.append(result)

            # 分组
            self.categorize_node(node_dir.name, result)

        return self.generate_report()

    def analyze_node(self, node_dir: Path) -> Dict:
        """分析单个节点的依赖"""
        result = {
            "name": node_dir.name,
            "has_requirements": False,
            "requires_numpy2": False,
            "requires_numpy1": False,
            "has_special_deps": [],
            "dependencies": [],
            "python_version": None,
        }

        # 检查 requirements.txt
        req_file = node_dir / "requirements.txt"
        if req_file.exists():
            result["has_requirements"] = True
            deps = self.parse_requirements(req_file)
            result["dependencies"] = deps

            # 检查 numpy 版本要求
            for dep in deps:
                if "numpy" in dep.lower():
                    if ">=2" in dep or ">2" in dep:
                        result["requires_numpy2"] = True
                    elif "<2" in dep:
                        result["requires_numpy1"] = True

                # 检查特殊依赖
                if any(x in dep.lower() for x in ["tensorflow", "jax", "mxnet"]):
                    result["has_special_deps"].append(dep)

        # 检查 pyproject.toml
        pyproject = node_dir / "pyproject.toml"
        if pyproject.exists():
            try:
                import tomli
                with open(pyproject, 'rb') as f:
                    data = tomli.load(f)
                    if 'project' in data and 'dependencies' in data['project']:
                        result["dependencies"].extend(data['project']['dependencies'])
            except:
                pass

        # 检查 Python 代码导入
        result["imports"] = self.analyze_imports(node_dir)

        return result

    def parse_requirements(self, req_file: Path) -> List[str]:
        """解析 requirements.txt"""
        deps = []
        try:
            with open(req_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        deps.append(line)
        except:
            pass
        return deps

    def analyze_imports(self, node_dir: Path) -> Set[str]:
        """分析 Python 文件的导入"""
        imports = set()
        for py_file in node_dir.glob("**/*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    tree = ast.parse(f.read())
                    for node in ast.walk(tree):
                        if isinstance(node, ast.Import):
                            for alias in node.names:
                                imports.add(alias.name.split('.')[0])
                        elif isinstance(node, ast.ImportFrom):
                            if node.module:
                                imports.add(node.module.split('.')[0])
            except:
                continue
        return imports

    def categorize_node(self, node_name: str, result: Dict):
        """将节点分类到不同环境"""
        # 优先级判断
        if result["requires_numpy2"]:
            self.node_groups["numpy2"].append(node_name)
        elif result["requires_numpy1"]:
            self.node_groups["main"].append(node_name)
        elif result["has_special_deps"]:
            # 特殊依赖需要单独环境
            for dep in result["has_special_deps"]:
                if "tensorflow" in dep.lower():
                    if "tensorflow" not in self.node_groups["special"]:
                        self.node_groups["special"]["tensorflow"] = []
                    self.node_groups["special"]["tensorflow"].append(node_name)
        else:
            # 默认主环境
            self.node_groups["main"].append(node_name)

    def generate_report(self) -> Dict:
        """生成分析报告"""
        report = {
            "total_nodes": len(self.analysis_results),
            "groups": {
                "main": {
                    "count": len(self.node_groups["main"]),
                    "nodes": self.node_groups["main"]
                },
                "numpy2": {
                    "count": len(self.node_groups["numpy2"]),
                    "nodes": self.node_groups["numpy2"]
                },
                "legacy": {
                    "count": len(self.node_groups["legacy"]),
                    "nodes": self.node_groups["legacy"]
                },
                "special": self.node_groups["special"]
            },
            "details": self.analysis_results
        }

        return report

    def export_configs(self, output_dir: Path):
        """导出环境配置文件"""
        output_dir.mkdir(parents=True, exist_ok=True)

        # 生成每个环境的 requirements.txt
        for env_name in ["main", "numpy2", "legacy"]:
            nodes = self.node_groups[env_name]
            all_deps = set()

            for result in self.analysis_results:
                if result["name"] in nodes:
                    all_deps.update(result["dependencies"])

            # 写入文件
            req_file = output_dir / f"requirements_{env_name}.txt"
            with open(req_file, 'w') as f:
                f.write(f"# Environment: {env_name}\n")
                f.write(f"# Nodes: {len(nodes)}\n\n")
                for dep in sorted(all_deps):
                    f.write(f"{dep}\n")

            print(f"✅ 生成 {req_file}")

        # 生成节点映射配置
        mapping_file = output_dir / "node_environment_mapping.json"
        with open(mapping_file, 'w') as f:
            json.dump(self.node_groups, f, indent=2)
        print(f"✅ 生成 {mapping_file}")

def main():
    custom_nodes_dir = "/home/ubuntu/shenglin/huge_banana/ComfyUI/custom_nodes"
    output_dir = Path("/home/ubuntu/shenglin/huge_banana/ComfyUI/environments")

    analyzer = NodeDependencyAnalyzer(custom_nodes_dir)
    report = analyzer.analyze_all_nodes()

    # 打印报告
    print("\n" + "="*60)
    print("📊 节点依赖分析报告")
    print("="*60)
    print(f"总节点数: {report['total_nodes']}")
    print(f"\n环境分组:")
    print(f"  • 主环境 (numpy 1.x):  {report['groups']['main']['count']} 个节点")
    print(f"  • NumPy 2.x 环境:      {report['groups']['numpy2']['count']} 个节点")
    print(f"  • Legacy 环境:         {report['groups']['legacy']['count']} 个节点")
    print(f"  • 特殊环境:            {len(report['groups']['special'])} 个分组")

    # 导出配置
    analyzer.export_configs(output_dir)

    # 保存完整报告
    report_file = output_dir / "analysis_report.json"
    with open(report_file, 'w') as f:
        json.dump(report, f, indent=2)
    print(f"\n✅ 完整报告保存到: {report_file}")

if __name__ == "__main__":
    main()
