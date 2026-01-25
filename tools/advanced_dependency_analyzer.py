#!/usr/bin/env python3
"""
ComfyUI 高级依赖分析工具 - 全面版
识别所有类型的依赖冲突，智能分组节点
"""

import os
import sys
import json
import ast
import re
from pathlib import Path
from typing import Dict, List, Set, Tuple
from collections import defaultdict
from packaging import version
from packaging.specifiers import SpecifierSet, InvalidSpecifier

class AdvancedDependencyAnalyzer:
    """高级依赖分析器 - 识别所有冲突类型"""

    # 关键库的冲突检测
    CRITICAL_PACKAGES = {
        'numpy': {'1.x': '<2.0', '2.x': '>=2.0'},
        'torch': {'1.x': '<2.0', '2.x': '>=2.0'},
        'tensorflow': {'1.x': '<2.0', '2.x': '>=2.0'},
        'opencv-python': {'4.8': '>=4.8,<4.10', '4.10+': '>=4.10'},
        'transformers': {'4.30': '<4.40', '4.40+': '>=4.40'},
        'diffusers': {'0.20': '<0.30', '0.30+': '>=0.30'},
        'scipy': {'1.10': '<1.12', '1.12+': '>=1.12'},
        'pillow': {'9.x': '<10.0', '10.x': '>=10.0,<11.0', '11.x+': '>=11.0'},
        'onnxruntime': {'cpu': 'onnxruntime', 'gpu': 'onnxruntime-gpu'},
    }

    # 互斥依赖（不能同时存在）
    MUTUALLY_EXCLUSIVE = [
        ['tensorflow', 'tensorflow-gpu'],
        ['onnxruntime', 'onnxruntime-gpu'],
        ['opencv-python', 'opencv-contrib-python', 'opencv-python-headless'],
        ['torch', 'torch-cpu', 'torch-cuda'],
    ]

    # 平台特定依赖
    PLATFORM_SPECIFIC = {
        'triton': ['linux'],
        'windows-curses': ['windows'],
        'pyobjc': ['darwin'],
    }

    def __init__(self, custom_nodes_dir: str):
        self.custom_nodes_dir = Path(custom_nodes_dir)
        self.all_dependencies = defaultdict(list)  # package -> [(node, version_spec)]
        self.conflict_matrix = defaultdict(set)  # node -> conflicting nodes
        self.environment_groups = {}
        self.analysis_report = {
            'total_nodes': 0,
            'conflicts_found': 0,
            'environments_needed': 0,
            'critical_conflicts': [],
            'recommendations': [],
        }

    def analyze_all(self):
        """执行完整分析"""
        print("🔍 开始全面依赖分析...")

        # 步骤1: 收集所有依赖
        print("\n📦 步骤 1/5: 收集节点依赖...")
        node_deps = self._collect_all_dependencies()

        # 步骤2: 检测版本冲突
        print("\n⚠️  步骤 2/5: 检测版本冲突...")
        conflicts = self._detect_version_conflicts(node_deps)

        # 步骤3: 检测互斥依赖
        print("\n🔀 步骤 3/5: 检测互斥依赖...")
        exclusive_conflicts = self._detect_exclusive_conflicts(node_deps)

        # 步骤4: 构建冲突图
        print("\n🕸️  步骤 4/5: 构建冲突关系图...")
        conflict_graph = self._build_conflict_graph(conflicts, exclusive_conflicts)

        # 步骤5: 智能分组
        print("\n🧩 步骤 5/5: 智能环境分组...")
        groups = self._intelligent_grouping(conflict_graph, node_deps)

        # 生成报告
        report = self._generate_comprehensive_report(groups, conflicts)

        return report

    def _collect_all_dependencies(self) -> Dict[str, Dict]:
        """收集所有节点的依赖"""
        node_dependencies = {}

        for node_dir in self.custom_nodes_dir.iterdir():
            if not node_dir.is_dir() or node_dir.name.startswith('.'):
                continue

            deps = self._parse_node_dependencies(node_dir)
            if deps:
                node_dependencies[node_dir.name] = deps

        self.analysis_report['total_nodes'] = len(node_dependencies)
        return node_dependencies

    def _parse_node_dependencies(self, node_dir: Path) -> Dict:
        """解析单个节点的所有依赖信息"""
        result = {
            'requirements': [],
            'python_version': None,
            'system_deps': [],
            'imports': set(),
            'conflicts': [],
        }

        # 解析 requirements.txt
        req_file = node_dir / "requirements.txt"
        if req_file.exists():
            result['requirements'] = self._parse_requirements_file(req_file)

        # 解析 pyproject.toml
        pyproject = node_dir / "pyproject.toml"
        if pyproject.exists():
            toml_deps = self._parse_pyproject_toml(pyproject)
            result['requirements'].extend(toml_deps.get('dependencies', []))
            result['python_version'] = toml_deps.get('python_version')

        # 解析 setup.py
        setup_file = node_dir / "setup.py"
        if setup_file.exists():
            setup_deps = self._parse_setup_py(setup_file)
            result['requirements'].extend(setup_deps)

        # 分析代码导入
        result['imports'] = self._analyze_code_imports(node_dir)

        # 检测特殊要求
        result['special_requirements'] = self._detect_special_requirements(
            result['requirements'],
            result['imports']
        )

        return result

    def _parse_requirements_file(self, req_file: Path) -> List[Dict]:
        """解析 requirements.txt，提取包名和版本约束"""
        dependencies = []

        try:
            with open(req_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()

                    # 跳过注释和空行
                    if not line or line.startswith('#'):
                        continue

                    # 解析依赖行
                    dep_info = self._parse_dependency_line(line)
                    if dep_info:
                        dependencies.append(dep_info)
        except Exception as e:
            print(f"  ⚠️  解析失败 {req_file}: {e}")

        return dependencies

    def _parse_dependency_line(self, line: str) -> Dict:
        """解析单行依赖"""
        # 移除条件标记
        if ';' in line:
            line, condition = line.split(';', 1)
            line = line.strip()
        else:
            condition = None

        # 提取包名和版本
        match = re.match(r'^([a-zA-Z0-9_\-\[\]\.]+)([><=!~]+.+)?$', line)
        if not match:
            return None

        package_name = match.group(1).lower()
        version_spec = match.group(2) or ''

        return {
            'package': package_name,
            'version_spec': version_spec.strip() if version_spec else '',
            'condition': condition.strip() if condition else None,
            'raw': line
        }

    def _parse_pyproject_toml(self, pyproject: Path) -> Dict:
        """解析 pyproject.toml"""
        try:
            import tomli
            with open(pyproject, 'rb') as f:
                data = tomli.load(f)

            result = {}
            if 'project' in data:
                project = data['project']
                result['dependencies'] = []

                # 提取依赖
                if 'dependencies' in project:
                    for dep in project['dependencies']:
                        if isinstance(dep, str):
                            dep_info = self._parse_dependency_line(dep)
                            if dep_info:
                                result['dependencies'].append(dep_info)

                # 提取 Python 版本要求
                if 'requires-python' in project:
                    result['python_version'] = project['requires-python']

            return result
        except Exception as e:
            return {}

    def _parse_setup_py(self, setup_file: Path) -> List[Dict]:
        """解析 setup.py"""
        dependencies = []
        try:
            with open(setup_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # 查找 install_requires
            match = re.search(r'install_requires\s*=\s*\[(.*?)\]', content, re.DOTALL)
            if match:
                deps_str = match.group(1)
                for line in deps_str.split(','):
                    line = line.strip().strip('"\'')
                    if line:
                        dep_info = self._parse_dependency_line(line)
                        if dep_info:
                            dependencies.append(dep_info)
        except:
            pass

        return dependencies

    def _analyze_code_imports(self, node_dir: Path) -> Set[str]:
        """分析 Python 代码的导入"""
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

    def _detect_special_requirements(self, requirements: List[Dict], imports: Set[str]) -> Dict:
        """检测特殊要求"""
        special = {
            'needs_gpu': False,
            'needs_cuda': False,
            'heavy_compute': False,
            'audio_processing': False,
            'video_processing': False,
            'deep_learning': False,
            'platform_specific': [],
        }

        # 检查 GPU/CUDA 需求
        gpu_packages = {'torch', 'tensorflow-gpu', 'onnxruntime-gpu', 'cupy'}
        if any(pkg in str(requirements) for pkg in gpu_packages) or \
           any(pkg in imports for pkg in gpu_packages):
            special['needs_gpu'] = True
            special['needs_cuda'] = True

        # 检查深度学习框架
        dl_packages = {'torch', 'tensorflow', 'keras', 'jax'}
        if any(pkg in imports for pkg in dl_packages):
            special['deep_learning'] = True

        # 检查音频处理
        audio_packages = {'librosa', 'soundfile', 'audioread', 'torchaudio'}
        if any(pkg in imports for pkg in audio_packages):
            special['audio_processing'] = True

        # 检查视频处理
        video_packages = {'cv2', 'moviepy', 'decord', 'av'}
        if any(pkg in imports for pkg in video_packages):
            special['video_processing'] = True

        # 检查平台特定依赖
        for pkg, platforms in self.PLATFORM_SPECIFIC.items():
            if any(dep['package'] == pkg for dep in requirements):
                special['platform_specific'].append(pkg)

        return special

    def _detect_version_conflicts(self, node_deps: Dict) -> List[Dict]:
        """检测版本冲突"""
        conflicts = []

        # 为每个包收集所有版本需求
        package_requirements = defaultdict(list)
        for node_name, deps in node_deps.items():
            for dep in deps.get('requirements', []):
                pkg = dep['package']
                spec = dep['version_spec']
                package_requirements[pkg].append((node_name, spec))

        # 检测冲突
        for package, requirements in package_requirements.items():
            if len(requirements) < 2:
                continue

            # 检查是否有不兼容的版本要求
            conflict = self._check_version_compatibility(package, requirements)
            if conflict:
                conflicts.append(conflict)
                self.analysis_report['conflicts_found'] += 1

        return conflicts

    def _check_version_compatibility(self, package: str, requirements: List[Tuple]) -> Dict:
        """检查版本兼容性"""
        specifier_sets = []
        nodes_by_spec = defaultdict(list)

        for node_name, spec in requirements:
            if not spec:
                continue

            try:
                specifier = SpecifierSet(spec)
                specifier_sets.append(specifier)
                nodes_by_spec[spec].append(node_name)
            except InvalidSpecifier:
                continue

        if len(specifier_sets) < 2:
            return None

        # 检查是否有交集
        try:
            # 尝试找到满足所有约束的版本
            intersection = specifier_sets[0]
            for spec_set in specifier_sets[1:]:
                intersection = intersection & spec_set

            # 如果交集为空，说明有冲突
            if not any(intersection.filter(['0.0.0', '1.0.0', '2.0.0', '3.0.0'])):
                return {
                    'package': package,
                    'type': 'version_conflict',
                    'severity': self._assess_conflict_severity(package),
                    'requirements': dict(nodes_by_spec),
                    'recommendation': self._recommend_resolution(package, nodes_by_spec),
                }
        except:
            pass

        return None

    def _assess_conflict_severity(self, package: str) -> str:
        """评估冲突严重性"""
        if package in ['numpy', 'torch', 'tensorflow']:
            return 'critical'
        elif package in ['transformers', 'diffusers', 'opencv-python']:
            return 'high'
        elif package in ['scipy', 'pillow', 'scikit-image']:
            return 'medium'
        else:
            return 'low'

    def _recommend_resolution(self, package: str, nodes_by_spec: Dict) -> str:
        """推荐冲突解决方案"""
        node_counts = {spec: len(nodes) for spec, nodes in nodes_by_spec.items()}
        most_common = max(node_counts, key=node_counts.get)

        return f"建议使用版本 {most_common}（{node_counts[most_common]} 个节点）"

    def _detect_exclusive_conflicts(self, node_deps: Dict) -> List[Dict]:
        """检测互斥依赖冲突"""
        conflicts = []

        for node_name, deps in node_deps.items():
            packages = {dep['package'] for dep in deps.get('requirements', [])}

            # 检查互斥组
            for exclusive_group in self.MUTUALLY_EXCLUSIVE:
                found = [pkg for pkg in exclusive_group if pkg in packages]
                if len(found) > 1:
                    conflicts.append({
                        'node': node_name,
                        'type': 'mutually_exclusive',
                        'packages': found,
                        'severity': 'critical',
                    })

        return conflicts

    def _build_conflict_graph(self, version_conflicts: List, exclusive_conflicts: List) -> Dict:
        """构建冲突关系图"""
        graph = defaultdict(set)

        # 添加版本冲突边
        for conflict in version_conflicts:
            requirements = conflict['requirements']
            nodes_list = []
            for spec, nodes in requirements.items():
                nodes_list.extend(nodes)

            # 两两之间建立冲突边
            for i, node1 in enumerate(nodes_list):
                for node2 in nodes_list[i+1:]:
                    graph[node1].add(node2)
                    graph[node2].add(node1)

        return dict(graph)

    def _intelligent_grouping(self, conflict_graph: Dict, node_deps: Dict) -> Dict:
        """智能分组算法 - 图着色问题"""
        groups = {}
        node_to_group = {}
        current_group = 0

        # 首先处理有冲突的节点
        nodes_with_conflicts = set(conflict_graph.keys())

        # 节点按冲突数排序（冲突多的优先处理）
        conflict_nodes = sorted(
            nodes_with_conflicts,
            key=lambda n: len(conflict_graph.get(n, set())),
            reverse=True
        )

        for node in conflict_nodes:
            # 查找可用的组
            conflicts = conflict_graph.get(node, set())

            # 找到一个不冲突的组
            available_groups = []
            for group_id, group_nodes in groups.items():
                if not any(n in conflicts for n in group_nodes):
                    available_groups.append(group_id)

            if available_groups:
                # 使用现有组
                chosen_group = available_groups[0]
            else:
                # 创建新组
                chosen_group = current_group
                current_group += 1

            # 分配节点到组
            if chosen_group not in groups:
                groups[chosen_group] = []
            groups[chosen_group].append(node)
            node_to_group[node] = chosen_group

        # 然后把没有冲突的节点放入 main 组（组-1）
        main_group_id = -1  # 用-1表示main组
        groups[main_group_id] = []

        for node in node_deps.keys():
            if node not in node_to_group:
                groups[main_group_id].append(node)
                node_to_group[node] = main_group_id

        # 获取所有节点目录（包括没有依赖文件的）
        all_node_dirs = [d.name for d in Path(self.custom_nodes_dir).iterdir()
                        if d.is_dir() and not d.name.startswith('.')]

        # 把所有未分组的节点（无依赖文件的）也加入main
        for node in all_node_dirs:
            if node not in node_to_group:
                groups[main_group_id].append(node)
                node_to_group[node] = main_group_id

        # 命名组
        named_groups = self._name_groups(groups, node_deps)

        self.analysis_report['environments_needed'] = len(named_groups)

        return named_groups

    def _name_groups(self, groups: Dict, node_deps: Dict) -> Dict:
        """为组命名（基于主要特征）- 相同名称的组会合并"""
        named = {}

        for group_id, nodes in groups.items():
            # 组 -1 是 main 组（无冲突节点）
            if group_id == -1:
                name = 'main'
            else:
                # 分析组的特征并生成名称
                features = self._analyze_group_features(nodes, node_deps)
                name = self._generate_group_name(features, group_id)

            # 如果名称已存在，合并节点（而不是覆盖）
            if name in named:
                existing_nodes = named[name]['nodes']
                existing_nodes.extend(nodes)
                named[name]['count'] = len(existing_nodes)
                # 重新分析合并后的特征
                named[name]['features'] = self._analyze_group_features(existing_nodes, node_deps)
            else:
                features = self._analyze_group_features(nodes, node_deps)
                named[name] = {
                    'nodes': nodes,
                    'count': len(nodes),
                    'features': features,
                }

        return named

    def _analyze_group_features(self, nodes: List[str], node_deps: Dict) -> Dict:
        """分析组的特征"""
        features = {
            'numpy_version': set(),
            'torch_version': set(),
            'has_gpu': False,
            'has_audio': False,
            'has_video': False,
            'primary_packages': defaultdict(int),
        }

        for node in nodes:
            deps = node_deps.get(node, {})

            # 统计关键包版本
            for dep in deps.get('requirements', []):
                pkg = dep['package']
                spec = dep['version_spec']

                if pkg == 'numpy':
                    if '>=2' in spec or '>2' in spec:
                        features['numpy_version'].add('2.x')
                    elif '<2' in spec:
                        features['numpy_version'].add('1.x')

                if pkg == 'torch':
                    if '>=2' in spec:
                        features['torch_version'].add('2.x')
                    elif '<2' in spec:
                        features['torch_version'].add('1.x')

                features['primary_packages'][pkg] += 1

            # 特殊要求
            special = deps.get('special_requirements', {})
            if special.get('needs_gpu'):
                features['has_gpu'] = True
            if special.get('audio_processing'):
                features['has_audio'] = True
            if special.get('video_processing'):
                features['has_video'] = True

        return features

    def _generate_group_name(self, features: Dict, group_id: int) -> str:
        """生成组名 - 简化版，减少环境数量"""
        # 核心判断：是否需要 NumPy 1.x
        needs_numpy1 = '1.x' in features.get('numpy_version', set())

        # 如果需要 NumPy 1.x，放入 numpy1_gpu 环境
        if needs_numpy1:
            return 'numpy1_gpu'

        # 如果有音频或视频处理需求，放入 gpu_media 环境
        has_media = features.get('has_audio') or features.get('has_video')
        if has_media:
            return 'gpu_media'

        # 其他所有节点放入 main 环境
        return 'main'

    def _generate_comprehensive_report(self, groups: Dict, conflicts: List) -> Dict:
        """生成综合报告"""
        report = {
            'summary': self.analysis_report,
            'groups': groups,
            'conflicts': conflicts,
            'recommendations': self._generate_recommendations(groups, conflicts),
        }

        return report

    def _generate_recommendations(self, groups: Dict, conflicts: List) -> List[str]:
        """生成建议"""
        recommendations = []

        # 基于组数量的建议
        num_groups = len(groups)
        if num_groups == 1:
            recommendations.append("✅ 所有节点可以在单一环境运行，无需微服务")
        elif num_groups <= 3:
            recommendations.append(f"✅ 需要 {num_groups} 个环境，微服务架构可行")
        else:
            recommendations.append(f"⚠️  需要 {num_groups} 个环境，考虑合并相近环境")

        # 基于冲突的建议
        critical_conflicts = [c for c in conflicts if c.get('severity') == 'critical']
        if critical_conflicts:
            recommendations.append(f"🔴 发现 {len(critical_conflicts)} 个严重冲突，必须隔离")

        # 性能建议
        max_group_size = max(g['count'] for g in groups.values())
        min_group_size = min(g['count'] for g in groups.values())

        if max_group_size / min_group_size > 10:
            recommendations.append("⚡ 环境大小差异大，考虑重新平衡")

        return recommendations

    def export_results(self, output_dir: Path, full_report: Dict = None):
        """导出分析结果"""
        output_dir.mkdir(parents=True, exist_ok=True)

        # 导出完整报告
        report_file = output_dir / 'comprehensive_analysis.json'
        with open(report_file, 'w') as f:
            # 需要自定义 JSON 编码器处理 set
            import json

            class SetEncoder(json.JSONEncoder):
                def default(self, obj):
                    if isinstance(obj, set):
                        return list(obj)
                    if isinstance(obj, defaultdict):
                        return dict(obj)
                    return json.JSONEncoder.default(self, obj)

            # 使用完整报告（包含groups）而不仅仅是summary
            data_to_export = full_report if full_report else self.analysis_report
            json.dump(data_to_export, f, indent=2, cls=SetEncoder, ensure_ascii=False)

        print(f"\n✅ 完整报告: {report_file}")

def main():
    custom_nodes_dir = "/home/ubuntu/shenglin/huge_banana/ComfyUI/custom_nodes"
    output_dir = Path("/home/ubuntu/shenglin/huge_banana/ComfyUI/environments")

    analyzer = AdvancedDependencyAnalyzer(custom_nodes_dir)

    # 运行分析
    report = analyzer.analyze_all()

    # 打印报告
    print("\n" + "="*70)
    print("📊 全面依赖分析报告")
    print("="*70)

    print(f"\n总节点数: {report['summary']['total_nodes']}")
    print(f"发现冲突: {report['summary']['conflicts_found']}")
    print(f"需要环境: {report['summary']['environments_needed']}")

    print(f"\n🏗️  环境分组:")
    for env_name, env_data in report['groups'].items():
        print(f"\n  【{env_name}】- {env_data['count']} 个节点")
        features = env_data['features']
        if features['numpy_version']:
            print(f"    NumPy: {', '.join(features['numpy_version'])}")
        if features['torch_version']:
            print(f"    Torch: {', '.join(features['torch_version'])}")
        if features['has_gpu']:
            print(f"    GPU支持: ✓")

    print(f"\n💡 建议:")
    for rec in report['recommendations']:
        print(f"  {rec}")

    # 导出（传递完整报告）
    analyzer.export_results(output_dir, report)

if __name__ == "__main__":
    main()
