# Polyglot Math Library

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

## 许可证

MIT License
