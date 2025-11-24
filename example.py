#!/usr/bin/env python3
"""
使用示例 - 演示如何使用 Polyglot Math Library
"""

import sys
import os

# 添加源码目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src', 'python'))


def example_basic_operations():
    """基本操作示例"""
    import polyglot_math as pm
    
    print("=== 基本操作示例 ===\n")
    
    # 创建向量
    a = [1.0, 2.0, 3.0, 4.0, 5.0]
    b = [5.0, 4.0, 3.0, 2.0, 1.0]
    
    # 点积
    dot = pm.dot_product(a, b)
    print(f"向量 a: {a}")
    print(f"向量 b: {b}")
    print(f"点积 a·b: {dot}")
    
    # 向量加法
    c = pm.vector_add(a, b)
    print(f"向量加法 a+b: {list(c)}")
    
    # 标量乘法
    scaled = pm.vector_scale(a, 2.0)
    print(f"标量乘法 a*2: {list(scaled)}")
    
    # 求和
    total = pm.fast_sum(a)
    print(f"数组求和: {total}")


def example_statistics():
    """统计函数示例"""
    import polyglot_math as pm
    
    print("\n=== 统计函数示例 ===\n")
    
    data = [23.0, 45.0, 67.0, 89.0, 12.0, 34.0, 56.0, 78.0, 90.0, 11.0]
    
    print(f"数据: {data}")
    print(f"平均值: {pm.mean(data):.2f}")
    print(f"方差: {pm.variance(data):.2f}")
    print(f"标准差: {pm.std_dev(data):.2f}")


def example_vector_class():
    """Vector 类示例"""
    import polyglot_math as pm
    
    print("\n=== Vector 类示例 ===\n")
    
    # 创建向量
    v1 = pm.Vector([3.0, 4.0])
    v2 = pm.Vector([1.0, 2.0])
    
    print(f"v1 = {v1}")
    print(f"v2 = {v2}")
    
    # 运算
    print(f"\nv1 + v2 = {v1 + v2}")
    print(f"v1 * 3 = {v1 * 3}")
    print(f"v1 · v2 = {v1.dot(v2)}")
    
    # 范数和归一化
    print(f"\n||v1|| = {v1.norm()}")
    print(f"v1 归一化 = {v1.normalize()}")


def example_large_array():
    """大数组处理示例"""
    import polyglot_math as pm
    import time
    
    print("\n=== 大数组处理示例 ===\n")
    
    # 创建大数组
    size = 1000000
    large_array = [float(i) for i in range(size)]
    
    print(f"数组大小: {size:,}")
    
    # 测量求和时间
    start = time.perf_counter()
    result = pm.fast_sum(large_array)
    elapsed = time.perf_counter() - start
    
    print(f"求和结果: {result:,.0f}")
    print(f"耗时: {elapsed*1000:.2f} ms")
    
    # 与纯 Python 对比
    start = time.perf_counter()
    py_result = sum(large_array)
    py_elapsed = time.perf_counter() - start
    
    print(f"\nPython sum() 耗时: {py_elapsed*1000:.2f} ms")
    print(f"加速比: {py_elapsed/elapsed:.1f}x")


def main():
    """主函数"""
    print("=" * 60)
    print("Polyglot Math Library - 使用示例")
    print("=" * 60)
    
    try:
        import polyglot_math as pm
        print(f"\n库版本: {pm.get_version()}")
        print(f"库描述: {pm.get_description()}")
        
        example_basic_operations()
        example_statistics()
        example_vector_class()
        example_large_array()
        
        print("\n" + "=" * 60)
        print("示例运行完成!")
        print("=" * 60)
        
    except ImportError as e:
        print(f"\n错误: {e}")
        print("\n请先构建项目:")
        print("  make")
        print("\n然后运行示例:")
        print("  python3 example.py")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
