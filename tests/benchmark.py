#!/usr/bin/env python3
"""
性能基准测试 - 比较 Python / C / C+SSE / Assembly 实现
"""

import sys
import os
import time
import ctypes

# 添加源码目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src', 'python'))

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False
    print("警告: NumPy 未安装，将跳过 NumPy 对比测试")


def benchmark_function(func, *args, iterations=1000):
    """测量函数执行时间"""
    # 预热
    for _ in range(10):
        func(*args)
    
    # 正式测量
    start = time.perf_counter()
    for _ in range(iterations):
        func(*args)
    end = time.perf_counter()
    
    return (end - start) / iterations * 1e6  # 返回微秒


def print_comparison(name, times_dict, baseline_key='Pure Python'):
    """打印性能对比表"""
    print(f"\n--- {name} ---")
    print(f"{'实现':<20} {'时间 (μs)':>12} {'加速比':>10}")
    print("-" * 44)
    
    baseline = times_dict.get(baseline_key, 1)
    for impl, time_us in times_dict.items():
        speedup = baseline / time_us if time_us > 0 else 0
        print(f"{impl:<20} {time_us:>12.2f} {speedup:>9.1f}x")


def run_benchmarks():
    """运行基准测试"""
    try:
        import polyglot_math as pm
        
        # 直接获取库引用，避免每次调用的封装开销
        lib = pm._get_lib()._lib
        
        print("=" * 70)
        print("Polyglot Math Library - 多语言性能对比")
        print("=" * 70)
        print(f"\n版本: {pm.get_version()}")
        print("\n对比实现:")
        print("  • Pure Python   - 纯 Python 循环")
        print("  • NumPy         - NumPy 库 (C 后端)")
        print("  • C (no SIMD)   - 纯 C 循环实现")
        print("  • C + SSE       - C 语言 + SSE Intrinsics")
        print("  • ASM SIMD      - 手写 x86_64 汇编 + SSE")
        print("\n注: C/ASM 测试直接使用 numpy 数组指针，最小化 FFI 开销")
        
        # 测试不同大小的数组
        sizes = [100, 1000, 10000, 100000, 1000000]
        
        for size in sizes:
            print(f"\n{'='*70}")
            print(f"数组大小: {size:,}")
            print(f"{'='*70}")
            
            # 准备测试数据 - 直接用 numpy 数组
            a_np = np.arange(size, dtype=np.float32)
            b_np = np.arange(size, dtype=np.float32) * 2
            
            # 获取指针 (避免重复转换)
            ptr_a = a_np.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
            ptr_b = b_np.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
            n = ctypes.c_size_t(size)
            
            # Python list 版本
            a_list = a_np.tolist()
            b_list = b_np.tolist()
            
            # 根据数组大小调整迭代次数
            if size <= 1000:
                iters = 10000
            elif size <= 10000:
                iters = 1000
            elif size <= 100000:
                iters = 100
            else:
                iters = 50
            
            # =================================================================
            # 点积测试
            # =================================================================
            times = {}
            
            # Pure Python
            def python_dot():
                return sum(x * y for x, y in zip(a_list, b_list))
            times['Pure Python'] = benchmark_function(python_dot, iterations=max(10, iters//10))
            
            # NumPy
            if HAS_NUMPY:
                times['NumPy'] = benchmark_function(lambda: np.dot(a_np, b_np), iterations=iters)
            
            # C (no SIMD) - 直接调用，绕过封装
            times['C (no SIMD)'] = benchmark_function(
                lambda: lib.c_array_dot_product(ptr_a, ptr_b, n), iterations=iters)
            
            # C + SSE
            times['C + SSE'] = benchmark_function(
                lambda: lib.c_simd_array_dot_product(ptr_a, ptr_b, n), iterations=iters)
            
            # ASM SIMD
            times['ASM SIMD'] = benchmark_function(
                lambda: lib.array_dot_product(ptr_a, ptr_b, n), iterations=iters)
            
            print_comparison("向量点积", times)
            
            # =================================================================
            # 数组求和测试
            # =================================================================
            times = {}
            
            # Pure Python
            times['Pure Python'] = benchmark_function(lambda: sum(a_list), iterations=max(10, iters//10))
            
            # NumPy
            if HAS_NUMPY:
                times['NumPy'] = benchmark_function(lambda: np.sum(a_np), iterations=iters)
            
            # C (no SIMD)
            times['C (no SIMD)'] = benchmark_function(
                lambda: lib.c_array_sum(ptr_a, n), iterations=iters)
            
            # C + SSE
            times['C + SSE'] = benchmark_function(
                lambda: lib.c_simd_array_sum(ptr_a, n), iterations=iters)
            
            # ASM SIMD
            times['ASM SIMD'] = benchmark_function(
                lambda: lib.array_sum(ptr_a, n), iterations=iters)
            
            print_comparison("数组求和", times)
            
            # =================================================================
            # 向量加法测试
            # =================================================================
            times = {}
            result_np = np.zeros(size, dtype=np.float32)
            ptr_result = result_np.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
            
            # Pure Python
            def python_add():
                return [x + y for x, y in zip(a_list, b_list)]
            times['Pure Python'] = benchmark_function(python_add, iterations=max(10, iters//10))
            
            # NumPy
            if HAS_NUMPY:
                times['NumPy'] = benchmark_function(lambda: a_np + b_np, iterations=iters)
            
            # C (no SIMD)
            times['C (no SIMD)'] = benchmark_function(
                lambda: lib.c_array_add(ptr_a, ptr_b, ptr_result, n), iterations=iters)
            
            # C + SSE
            times['C + SSE'] = benchmark_function(
                lambda: lib.c_simd_array_add(ptr_a, ptr_b, ptr_result, n), iterations=iters)
            
            # ASM SIMD
            times['ASM SIMD'] = benchmark_function(
                lambda: lib.array_add(ptr_a, ptr_b, ptr_result, n), iterations=iters)
            
            print_comparison("向量加法", times)
        
        # =================================================================
        # 总结
        # =================================================================
        print("\n" + "=" * 70)
        print("性能分析总结")
        print("=" * 70)
        print("""
层次对比:
  ┌─────────────────────────────────────────────────────────────────┐
  │  Pure Python  │  最慢，但编写简单，适合原型开发                   │
  ├───────────────┼─────────────────────────────────────────────────┤
  │  NumPy        │  通用优化，C 后端，适合大多数场景                 │
  ├───────────────┼─────────────────────────────────────────────────┤
  │  C (no SIMD)  │  基础 C 实现，编译器自动优化                      │
  ├───────────────┼─────────────────────────────────────────────────┤
  │  C + SSE      │  手动 SIMD 优化，显式使用向量指令                 │
  ├───────────────┼─────────────────────────────────────────────────┤
  │  ASM SIMD     │  手写汇编，完全控制指令和寄存器                   │
  └─────────────────────────────────────────────────────────────────┘

结论:
  • 小数组: FFI 调用开销占主导，NumPy 优势明显
  • 大数组: C/ASM SIMD 优化效果显现
  • C + SSE Intrinsics 和手写汇编性能通常相近
  • 现代编译器 (-O2) 可以自动向量化简单循环
  • 推荐: 大多数场景用 NumPy 或 C + Intrinsics
""")
        
        print("=" * 70)
        print("基准测试完成!")
        print("=" * 70)
        
        return 0
        
    except ImportError as e:
        print(f"导入错误: {e}")
        print("\n请先构建项目: cd build && make")
        return 1
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(run_benchmarks())
