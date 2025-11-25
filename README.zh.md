# Polyglot Math Library

[English](README.md)

一个多语言混合的高性能数学计算库，展示了 Python、C/C++ 和汇编语言的协作。

## 项目结构

```
polyglot_project/
├── include/              # C/C++ 头文件
│   └── math_core.h
├── src/
│   ├── asm/             # x86_64 汇编代码 (SIMD 优化)
│   │   └── fast_math.asm
│   ├── cpp/             # C/C++ 逻辑层
│   │   ├── math_core.cpp
│   │   └── exports.cpp
│   └── python/          # Python 接口层
│       ├── __init__.py
│       └── polyglot_math.py
├── tests/               # 测试代码
│   ├── test_basic.py
│   └── benchmark.py
├── build/               # 构建输出目录 (CMake 生成)
├── CMakeLists.txt       # CMake 构建脚本
├── example.py           # 使用示例
└── README.md
```

## 架构设计

```
┌─────────────────────────────────────────────────────────────┐
│                      Python 应用层                           │
│                    (polyglot_math.py)                       │
│              高级 API、类封装、NumPy 集成                     │
└──────────────────────────┬──────────────────────────────────┘
                           │ ctypes FFI
┌──────────────────────────▼──────────────────────────────────┐
│                      C/C++ 逻辑层                            │
│                (math_core.cpp, exports.cpp)                 │
│           数据结构、内存管理、算法实现、API 导出               │
└──────────────────────────┬──────────────────────────────────┘
                           │ 函数调用
┌──────────────────────────▼──────────────────────────────────┐
│                    x86_64 汇编层                             │
│                    (fast_math.asm)                          │
│              SIMD 优化、性能敏感计算、底层操作                 │
└─────────────────────────────────────────────────────────────┘
```

## 性能基准测试

对比实现:
- **Pure Python** - 纯 Python 循环
- **NumPy** - NumPy 库 (C 后端)
- **C (no SIMD)** - 纯 C 循环实现
- **C + SSE** - C 语言 + SSE Intrinsics
- **ASM SIMD** - 手写 x86_64 汇编 + SSE

> 注: C/ASM 测试直接使用 numpy 数组指针，最小化 FFI 开销

### 向量点积性能

| 数组大小 | Pure Python | NumPy | C (no SIMD) | C + SSE | ASM SIMD |
|---------|-------------|-------|-------------|---------|----------|
| 100 | 2.67 μs (1.0x) | 0.36 μs (7.5x) | 0.45 μs (5.9x) | 0.44 μs (6.1x) | 0.44 μs (6.1x) |
| 1,000 | 27.45 μs (1.0x) | 0.39 μs (71.1x) | 0.86 μs (31.8x) | 0.51 μs (54.0x) | 0.53 μs (51.8x) |
| 10,000 | 252.67 μs (1.0x) | 1.02 μs (247.4x) | 4.25 μs (59.5x) | 1.47 μs (171.7x) | 1.46 μs (173.0x) |
| 100,000 | 2641.65 μs (1.0x) | 6.61 μs (399.7x) | 42.28 μs (62.5x) | 11.16 μs (236.8x) | 11.64 μs (226.9x) |
| 1,000,000 | 25614.91 μs (1.0x) | 100.82 μs (254.1x) | 388.38 μs (66.0x) | 108.43 μs (236.2x) | 108.83 μs (235.4x) |

### 数组求和性能

| 数组大小 | Pure Python | NumPy | C (no SIMD) | C + SSE | ASM SIMD |
|---------|-------------|-------|-------------|---------|----------|
| 100 | 0.31 μs (1.0x) | 1.19 μs (0.3x) | 0.34 μs (0.9x) | 0.32 μs (1.0x) | 0.32 μs (1.0x) |
| 1,000 | 2.46 μs (1.0x) | 1.38 μs (1.8x) | 0.67 μs (3.7x) | 0.39 μs (6.3x) | 0.41 μs (6.0x) |
| 10,000 | 21.03 μs (1.0x) | 2.80 μs (7.5x) | 4.20 μs (5.0x) | 1.26 μs (16.7x) | 1.70 μs (12.4x) |
| 100,000 | 261.78 μs (1.0x) | 13.61 μs (19.2x) | 41.24 μs (6.3x) | 9.86 μs (26.5x) | 9.92 μs (26.4x) |
| 1,000,000 | 2755.44 μs (1.0x) | 124.42 μs (22.1x) | 386.21 μs (7.1x) | 97.48 μs (28.3x) | 97.44 μs (28.3x) |

### 向量加法性能

| 数组大小 | Pure Python | NumPy | C (no SIMD) | C + SSE | ASM SIMD |
|---------|-------------|-------|-------------|---------|----------|
| 100 | 2.26 μs (1.0x) | 0.28 μs (8.1x) | 0.57 μs (4.0x) | 0.54 μs (4.2x) | 0.53 μs (4.3x) |
| 1,000 | 23.14 μs (1.0x) | 0.34 μs (68.1x) | 0.72 μs (32.0x) | 0.65 μs (35.4x) | 0.65 μs (35.4x) |
| 10,000 | 230.54 μs (1.0x) | 1.09 μs (211.7x) | 2.66 μs (86.5x) | 1.31 μs (176.3x) | 1.25 μs (184.1x) |
| 100,000 | 2488.95 μs (1.0x) | 14.07 μs (176.9x) | 22.52 μs (110.5x) | 10.90 μs (228.4x) | 9.54 μs (260.8x) |
| 1,000,000 | 30243.24 μs (1.0x) | 235.81 μs (128.3x) | 233.96 μs (129.3x) | 183.12 μs (165.2x) | 187.87 μs (161.0x) |


**结论:**
- **小数组 (< 1000)**: FFI 调用开销占主导，NumPy 优势明显
- **大数组 (> 10000)**: C/ASM SIMD 优化效果显现，可达 **200-400x** 加速
- **C + SSE ≈ ASM SIMD**: 性能几乎相同，现代编译器优化出色
- **推荐**: 大多数场景使用 NumPy 或 C + Intrinsics，极致优化场景使用手写汇编

## 依赖

- **NASM** - Netwide Assembler (汇编器)
- **GCC/G++** - C/C++ 编译器
- **Python 3** - Python 解释器
- **NumPy** - Python 数值计算库 (可选，用于测试)

### Ubuntu/Debian

```bash
sudo apt-get install nasm gcc g++ python3 python3-numpy
```

### Fedora/RHEL

```bash
sudo dnf install nasm gcc gcc-c++ python3 python3-numpy
```

### Arch Linux

```bash
sudo pacman -S nasm gcc python python-numpy
```

## 构建

```bash
# 创建构建目录并配置
mkdir -p build && cd build
cmake ..

# 构建项目
make

# 或者使用并行构建
make -j$(nproc)

# 调试构建
cmake -DCMAKE_BUILD_TYPE=Debug ..
make

# 清理
make clean
# 或完全清理
rm -rf build/

# 安装到系统 (可选)
sudo make install
```

## 运行测试

```bash
# 在 build 目录下运行
cd build

# 快速测试
make test-quick

# 性能基准测试
make benchmark

# 运行示例
make run-example
```

## 使用示例

```python
import sys
sys.path.insert(0, 'src/python')

import polyglot_math as pm

# 基本操作
a = [1.0, 2.0, 3.0, 4.0]
b = [5.0, 6.0, 7.0, 8.0]

# 点积 (使用汇编 SIMD 优化)
dot = pm.dot_product(a, b)
print(f"点积: {dot}")  # 70.0

# 向量加法
c = pm.vector_add(a, b)
print(f"向量加法: {list(c)}")  # [6.0, 8.0, 10.0, 12.0]

# 统计函数
data = [1.0, 2.0, 3.0, 4.0, 5.0]
print(f"平均值: {pm.mean(data)}")
print(f"标准差: {pm.std_dev(data)}")

# 面向对象 API
v1 = pm.Vector([3.0, 4.0])
v2 = pm.Vector([1.0, 2.0])
print(f"v1 + v2 = {v1 + v2}")
print(f"v1 范数 = {v1.norm()}")
```

## API 文档

### 数组操作

| 函数 | 描述 |
|------|------|
| `dot_product(a, b)` | 计算两个向量的点积 |
| `vector_add(a, b)` | 向量加法 |
| `vector_scale(arr, scalar)` | 向量标量乘法 |
| `fast_sum(arr)` | 快速数组求和 |

### 统计函数

| 函数 | 描述 |
|------|------|
| `mean(arr)` | 计算平均值 |
| `variance(arr)` | 计算方差 (样本方差) |
| `std_dev(arr)` | 计算标准差 |

### Vector 类

```python
v = pm.Vector([1.0, 2.0, 3.0])

v.dot(other)      # 点积
v.norm()          # 范数
v.normalize()     # 归一化
v.sum()           # 求和
v + other         # 向量加法
v * scalar        # 标量乘法
```

## 性能优化

汇编模块使用以下优化技术：

1. **SSE SIMD 指令** - 单指令多数据并行计算
2. **循环展开** - 减少分支预测开销
3. **内存对齐** - 16字节对齐以优化 SIMD 加载/存储
4. **水平求和** - 使用 `haddps` 高效聚合 SIMD 结果

## 扩展

### 添加新的汇编函数

1. 在 `src/asm/fast_math.asm` 中添加函数
2. 在 `include/math_core.h` 中声明 `extern` 函数
3. 在 `src/cpp/exports.cpp` 中添加 C 封装
4. 在 `src/python/polyglot_math.py` 中添加 Python 接口

### 添加新的 C++ 函数

1. 在 `include/math_core.h` 中声明函数
2. 在 `src/cpp/math_core.cpp` 中实现
3. 在 `src/cpp/exports.cpp` 中添加导出
4. 在 `src/python/polyglot_math.py` 中添加 Python 接口