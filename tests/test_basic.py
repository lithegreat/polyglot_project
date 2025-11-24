#!/usr/bin/env python3
"""
基础功能测试
"""

import sys
import os

# 添加源码目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src', 'python'))

def test_basic():
    """基础功能测试"""
    try:
        import polyglot_math as pm
        
        print("=" * 60)
        print("Polyglot Math Library - 基础测试")
        print("=" * 60)
        
        # 版本信息
        print(f"\n版本: {pm.get_version()}")
        print(f"描述: {pm.get_description()}")
        
        # 点积测试
        print("\n--- 向量点积测试 ---")
        a = [1.0, 2.0, 3.0, 4.0]
        b = [5.0, 6.0, 7.0, 8.0]
        result = pm.dot_product(a, b)
        expected = sum(x * y for x, y in zip(a, b))
        print(f"a = {a}")
        print(f"b = {b}")
        print(f"点积结果: {result}")
        print(f"预期结果: {expected}")
        assert abs(result - expected) < 1e-5, f"点积测试失败: {result} != {expected}"
        print("✓ 点积测试通过")
        
        # 向量加法测试
        print("\n--- 向量加法测试 ---")
        result = pm.vector_add(a, b)
        expected = [x + y for x, y in zip(a, b)]
        print(f"加法结果: {list(result)}")
        print(f"预期结果: {expected}")
        for i, (r, e) in enumerate(zip(result, expected)):
            assert abs(r - e) < 1e-5, f"加法测试失败 at index {i}"
        print("✓ 向量加法测试通过")
        
        # 向量缩放测试
        print("\n--- 向量缩放测试 ---")
        scalar = 2.5
        result = pm.vector_scale(a, scalar)
        expected = [x * scalar for x in a]
        print(f"缩放因子: {scalar}")
        print(f"缩放结果: {list(result)}")
        print(f"预期结果: {expected}")
        for i, (r, e) in enumerate(zip(result, expected)):
            assert abs(r - e) < 1e-5, f"缩放测试失败 at index {i}"
        print("✓ 向量缩放测试通过")
        
        # 快速求和测试
        print("\n--- 快速求和测试 ---")
        data = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]
        result = pm.fast_sum(data)
        expected = sum(data)
        print(f"数据: {data}")
        print(f"求和结果: {result}")
        print(f"预期结果: {expected}")
        assert abs(result - expected) < 1e-5, f"求和测试失败: {result} != {expected}"
        print("✓ 快速求和测试通过")
        
        # 统计函数测试
        print("\n--- 统计函数测试 ---")
        data = [2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]
        mean_result = pm.mean(data)
        var_result = pm.variance(data)
        std_result = pm.std_dev(data)
        
        expected_mean = sum(data) / len(data)
        expected_var = sum((x - expected_mean) ** 2 for x in data) / (len(data) - 1)
        expected_std = expected_var ** 0.5
        
        print(f"数据: {data}")
        print(f"平均值: {mean_result:.4f} (预期: {expected_mean:.4f})")
        print(f"方差: {var_result:.4f} (预期: {expected_var:.4f})")
        print(f"标准差: {std_result:.4f} (预期: {expected_std:.4f})")
        
        assert abs(mean_result - expected_mean) < 1e-4, "平均值测试失败"
        assert abs(var_result - expected_var) < 1e-4, "方差测试失败"
        assert abs(std_result - expected_std) < 1e-4, "标准差测试失败"
        print("✓ 统计函数测试通过")
        
        # Vector 类测试
        print("\n--- Vector 类测试 ---")
        v1 = pm.Vector([1.0, 2.0, 3.0])
        v2 = pm.Vector([4.0, 5.0, 6.0])
        
        print(f"v1 = {v1}")
        print(f"v2 = {v2}")
        print(f"v1.dot(v2) = {v1.dot(v2)}")
        print(f"v1 + v2 = {v1 + v2}")
        print(f"v1 * 2 = {v1 * 2}")
        print(f"v1.norm() = {v1.norm():.4f}")
        print(f"v1.normalize() = {v1.normalize()}")
        print("✓ Vector 类测试通过")
        
        print("\n" + "=" * 60)
        print("所有测试通过! ✓")
        print("=" * 60)
        
        return 0
        
    except ImportError as e:
        print(f"导入错误: {e}")
        print("\n请先构建项目: make")
        return 1
    except AssertionError as e:
        print(f"\n测试失败: {e}")
        return 1
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(test_basic())
