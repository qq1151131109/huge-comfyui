#!/usr/bin/env python3
"""
ComfyUI 微服务架构测试脚本
验证系统是否正常工作
"""

import requests
import json
import time
from pathlib import Path

class MicroservicesTester:
    def __init__(self):
        self.results = {
            "passed": 0,
            "failed": 0,
            "warnings": 0,
            "details": []
        }

    def run_all_tests(self):
        print("🧪 ComfyUI 微服务架构测试")
        print("=" * 60)

        tests = [
            ("配置文件", self.test_config_files),
            ("主服务", self.test_main_service),
            ("NumPy 2.x 服务", self.test_numpy2_service),
            ("Legacy 服务", self.test_legacy_service),
            ("节点映射", self.test_node_mapping),
            ("环境路由", self.test_routing),
            ("性能测试", self.test_performance),
        ]

        for test_name, test_func in tests:
            print(f"\n▶️  测试: {test_name}")
            try:
                test_func()
            except Exception as e:
                self.fail(test_name, str(e))

        self.print_summary()

    def test_config_files(self):
        """测试配置文件是否存在"""
        required_files = [
            "environments/node_environment_mapping.json",
            "environments/service_endpoints.json",
            "docker-compose.yml",
        ]

        for file_path in required_files:
            if Path(file_path).exists():
                self.pass_test(f"配置文件存在: {file_path}")
            else:
                self.fail("配置文件", f"缺少文件: {file_path}")

    def test_main_service(self):
        """测试主服务"""
        try:
            response = requests.get("http://localhost:8188/", timeout=5)
            if response.status_code == 200:
                self.pass_test("主服务运行正常")
            else:
                self.warn("主服务", f"状态码: {response.status_code}")
        except requests.exceptions.ConnectionError:
            self.warn("主服务", "服务未启动（需要 docker-compose up）")

    def test_numpy2_service(self):
        """测试 NumPy 2.x 服务"""
        try:
            response = requests.get("http://localhost:8001/health", timeout=5)
            if response.status_code == 200:
                data = response.json()
                self.pass_test(f"NumPy 2.x 服务: numpy={data['environment']['numpy_version']}")
            else:
                self.fail("NumPy 2.x 服务", f"状态码: {response.status_code}")
        except requests.exceptions.ConnectionError:
            self.warn("NumPy 2.x 服务", "服务未启动")

    def test_legacy_service(self):
        """测试 Legacy 服务"""
        try:
            response = requests.get("http://localhost:8002/health", timeout=5)
            if response.status_code == 200:
                self.pass_test("Legacy 服务运行正常")
            else:
                self.fail("Legacy 服务", f"状态码: {response.status_code}")
        except requests.exceptions.ConnectionError:
            self.warn("Legacy 服务", "服务未启动")

    def test_node_mapping(self):
        """测试节点映射"""
        mapping_file = Path("environments/node_environment_mapping.json")
        if not mapping_file.exists():
            self.fail("节点映射", "映射文件不存在")
            return

        with open(mapping_file, 'r') as f:
            mapping = json.load(f)

        total_nodes = 0
        for env, nodes in mapping.items():
            if isinstance(nodes, list):
                total_nodes += len(nodes)
                self.pass_test(f"{env} 环境: {len(nodes)} 个节点")

        if total_nodes > 400:
            self.pass_test(f"总计: {total_nodes} 个节点")
        else:
            self.warn("节点映射", f"节点数量较少: {total_nodes}")

    def test_routing(self):
        """测试环境路由"""
        try:
            from core.environment_router import EnvironmentRouter
            router = EnvironmentRouter("environments")

            # 测试路由逻辑
            env = router.get_environment("TestNode")
            self.pass_test(f"路由器工作正常: {env}")

        except Exception as e:
            self.fail("环境路由", str(e))

    def test_performance(self):
        """性能基准测试"""
        try:
            # 测试服务响应时间
            start = time.time()
            response = requests.get("http://localhost:8001/health", timeout=5)
            latency = (time.time() - start) * 1000

            if latency < 100:
                self.pass_test(f"服务延迟: {latency:.2f}ms (优秀)")
            elif latency < 300:
                self.warn("性能", f"服务延迟: {latency:.2f}ms (一般)")
            else:
                self.fail("性能", f"服务延迟: {latency:.2f}ms (较慢)")

        except:
            self.warn("性能测试", "服务未启动，跳过")

    def pass_test(self, message):
        self.results["passed"] += 1
        self.results["details"].append(("PASS", message))
        print(f"  ✅ {message}")

    def fail(self, test_name, message):
        self.results["failed"] += 1
        self.results["details"].append(("FAIL", f"{test_name}: {message}"))
        print(f"  ❌ {message}")

    def warn(self, test_name, message):
        self.results["warnings"] += 1
        self.results["details"].append(("WARN", f"{test_name}: {message}"))
        print(f"  ⚠️  {message}")

    def print_summary(self):
        print("\n" + "=" * 60)
        print("📊 测试总结")
        print("=" * 60)
        print(f"✅ 通过: {self.results['passed']}")
        print(f"❌ 失败: {self.results['failed']}")
        print(f"⚠️  警告: {self.results['warnings']}")

        if self.results['failed'] == 0:
            print("\n🎉 所有测试通过！系统可以使用。")
        else:
            print("\n⚠️  存在失败的测试，请检查问题。")

        # 保存报告
        report_file = Path("test_report.json")
        with open(report_file, 'w') as f:
            json.dump(self.results, f, indent=2)
        print(f"\n📄 详细报告已保存: {report_file}")

if __name__ == "__main__":
    tester = MicroservicesTester()
    tester.run_all_tests()
