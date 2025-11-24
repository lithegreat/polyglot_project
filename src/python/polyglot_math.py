"""
polyglot_math - Python 接口层

提供对 C/C++/Assembly 混合库的 Python 封装
"""

import ctypes
import numpy as np
from pathlib import Path
from typing import Optional, Union, List
import os


class PolyglotMathLib:
    """多语言数学库的 Python 封装类"""
    
    _instance = None
    _lib = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._lib is None:
            self._load_library()
            self._setup_functions()
    
    def _load_library(self):
        """加载共享库"""
        # 查找库文件
        lib_paths = [
            Path(__file__).parent.parent.parent / "build" / "libpolyglot_math.so",
            Path(__file__).parent.parent.parent / "build" / "libpolyglot_math.dylib",
            Path(__file__).parent.parent.parent / "libpolyglot_math.so",
            Path("/usr/local/lib/libpolyglot_math.so"),
        ]
        
        for path in lib_paths:
            if path.exists():
                self._lib = ctypes.CDLL(str(path))
                return
        
        raise RuntimeError(
            "无法找到 libpolyglot_math 共享库。请先运行 'make' 构建项目。\n"
            f"搜索路径: {[str(p) for p in lib_paths]}"
        )
    
    def _setup_functions(self):
        """设置函数签名"""
        lib = self._lib
        
        # 数组操作
        lib.array_dot_product.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_size_t
        ]
        lib.array_dot_product.restype = ctypes.c_float
        
        lib.array_add.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_size_t
        ]
        lib.array_add.restype = None
        
        lib.array_scale.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_float,
            ctypes.c_size_t
        ]
        lib.array_scale.restype = None
        
        lib.array_sum.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_size_t
        ]
        lib.array_sum.restype = ctypes.c_float
        
        # 统计函数
        lib.api_stats_mean.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_size_t
        ]
        lib.api_stats_mean.restype = ctypes.c_float
        
        lib.api_stats_variance.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_size_t
        ]
        lib.api_stats_variance.restype = ctypes.c_float
        
        lib.api_stats_std_dev.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_size_t
        ]
        lib.api_stats_std_dev.restype = ctypes.c_float
        
        # 版本信息
        lib.api_get_version.argtypes = []
        lib.api_get_version.restype = ctypes.c_char_p
        
        lib.api_get_description.argtypes = []
        lib.api_get_description.restype = ctypes.c_char_p
        
        # =================================================================
        # C 实现 (无 SIMD) - 用于性能对比
        # =================================================================
        lib.c_array_dot_product.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_size_t
        ]
        lib.c_array_dot_product.restype = ctypes.c_float
        
        lib.c_array_add.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_size_t
        ]
        lib.c_array_add.restype = None
        
        lib.c_array_scale.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_float,
            ctypes.c_size_t
        ]
        lib.c_array_scale.restype = None
        
        lib.c_array_sum.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_size_t
        ]
        lib.c_array_sum.restype = ctypes.c_float
        
        # =================================================================
        # C + SSE Intrinsics 实现 - 用于性能对比
        # =================================================================
        lib.c_simd_array_dot_product.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_size_t
        ]
        lib.c_simd_array_dot_product.restype = ctypes.c_float
        
        lib.c_simd_array_add.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_size_t
        ]
        lib.c_simd_array_add.restype = None
        
        lib.c_simd_array_scale.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_float,
            ctypes.c_size_t
        ]
        lib.c_simd_array_scale.restype = None
        
        lib.c_simd_array_sum.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_size_t
        ]
        lib.c_simd_array_sum.restype = ctypes.c_float


def _to_float_array(arr: Union[List[float], np.ndarray]) -> tuple:
    """将 Python 列表或 numpy 数组转换为 C float 数组"""
    if isinstance(arr, np.ndarray):
        arr = arr.astype(np.float32)
    else:
        arr = np.array(arr, dtype=np.float32)
    
    ptr = arr.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    return ptr, len(arr), arr


# 全局库实例
_lib_instance: Optional[PolyglotMathLib] = None


def _get_lib() -> PolyglotMathLib:
    """获取库实例"""
    global _lib_instance
    if _lib_instance is None:
        _lib_instance = PolyglotMathLib()
    return _lib_instance


# =============================================================================
# 公共 API
# =============================================================================

def dot_product(a: Union[List[float], np.ndarray], 
                b: Union[List[float], np.ndarray]) -> float:
    """
    计算两个向量的点积 (使用汇编 SIMD 优化)
    
    Args:
        a: 第一个向量
        b: 第二个向量
    
    Returns:
        点积结果
    
    Example:
        >>> dot_product([1, 2, 3], [4, 5, 6])
        32.0
    """
    lib = _get_lib()
    ptr_a, n_a, arr_a = _to_float_array(a)
    ptr_b, n_b, arr_b = _to_float_array(b)
    
    if n_a != n_b:
        raise ValueError(f"向量长度不匹配: {n_a} vs {n_b}")
    
    return lib._lib.array_dot_product(ptr_a, ptr_b, n_a)


def vector_add(a: Union[List[float], np.ndarray], 
               b: Union[List[float], np.ndarray]) -> np.ndarray:
    """
    向量加法 (使用汇编 SIMD 优化)
    
    Args:
        a: 第一个向量
        b: 第二个向量
    
    Returns:
        结果向量 (numpy array)
    """
    lib = _get_lib()
    ptr_a, n_a, arr_a = _to_float_array(a)
    ptr_b, n_b, arr_b = _to_float_array(b)
    
    if n_a != n_b:
        raise ValueError(f"向量长度不匹配: {n_a} vs {n_b}")
    
    result = np.zeros(n_a, dtype=np.float32)
    ptr_result = result.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    
    lib._lib.array_add(ptr_a, ptr_b, ptr_result, n_a)
    return result


def vector_scale(arr: Union[List[float], np.ndarray], 
                 scalar: float) -> np.ndarray:
    """
    向量标量乘法 (使用汇编 SIMD 优化)
    
    Args:
        arr: 输入向量
        scalar: 标量值
    
    Returns:
        缩放后的向量 (numpy array)
    """
    lib = _get_lib()
    
    # 创建副本以避免修改原数组
    if isinstance(arr, np.ndarray):
        result = arr.astype(np.float32).copy()
    else:
        result = np.array(arr, dtype=np.float32)
    
    ptr = result.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    lib._lib.array_scale(ptr, ctypes.c_float(scalar), len(result))
    
    return result


def fast_sum(arr: Union[List[float], np.ndarray]) -> float:
    """
    快速求和 (使用汇编 SIMD 优化)
    
    Args:
        arr: 输入数组
    
    Returns:
        元素总和
    """
    lib = _get_lib()
    ptr, n, arr_copy = _to_float_array(arr)
    return lib._lib.array_sum(ptr, n)


def mean(arr: Union[List[float], np.ndarray]) -> float:
    """
    计算平均值
    
    Args:
        arr: 输入数组
    
    Returns:
        平均值
    """
    lib = _get_lib()
    ptr, n, arr_copy = _to_float_array(arr)
    return lib._lib.api_stats_mean(ptr, n)


def variance(arr: Union[List[float], np.ndarray]) -> float:
    """
    计算方差 (样本方差, n-1)
    
    Args:
        arr: 输入数组
    
    Returns:
        方差
    """
    lib = _get_lib()
    ptr, n, arr_copy = _to_float_array(arr)
    return lib._lib.api_stats_variance(ptr, n)


def std_dev(arr: Union[List[float], np.ndarray]) -> float:
    """
    计算标准差
    
    Args:
        arr: 输入数组
    
    Returns:
        标准差
    """
    lib = _get_lib()
    ptr, n, arr_copy = _to_float_array(arr)
    return lib._lib.api_stats_std_dev(ptr, n)


def get_version() -> str:
    """获取库版本"""
    lib = _get_lib()
    return lib._lib.api_get_version().decode('utf-8')


def get_description() -> str:
    """获取库描述"""
    lib = _get_lib()
    return lib._lib.api_get_description().decode('utf-8')


# =============================================================================
# C 实现 API (用于性能对比)
# =============================================================================

def c_dot_product(a: Union[List[float], np.ndarray], 
                  b: Union[List[float], np.ndarray]) -> float:
    """点积 - 纯 C 实现 (无 SIMD)"""
    lib = _get_lib()
    ptr_a, n_a, arr_a = _to_float_array(a)
    ptr_b, n_b, arr_b = _to_float_array(b)
    if n_a != n_b:
        raise ValueError(f"向量长度不匹配: {n_a} vs {n_b}")
    return lib._lib.c_array_dot_product(ptr_a, ptr_b, n_a)


def c_vector_add(a: Union[List[float], np.ndarray], 
                 b: Union[List[float], np.ndarray]) -> np.ndarray:
    """向量加法 - 纯 C 实现 (无 SIMD)"""
    lib = _get_lib()
    ptr_a, n_a, arr_a = _to_float_array(a)
    ptr_b, n_b, arr_b = _to_float_array(b)
    if n_a != n_b:
        raise ValueError(f"向量长度不匹配: {n_a} vs {n_b}")
    result = np.zeros(n_a, dtype=np.float32)
    ptr_result = result.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    lib._lib.c_array_add(ptr_a, ptr_b, ptr_result, n_a)
    return result


def c_fast_sum(arr: Union[List[float], np.ndarray]) -> float:
    """快速求和 - 纯 C 实现 (无 SIMD)"""
    lib = _get_lib()
    ptr, n, arr_copy = _to_float_array(arr)
    return lib._lib.c_array_sum(ptr, n)


def c_simd_dot_product(a: Union[List[float], np.ndarray], 
                       b: Union[List[float], np.ndarray]) -> float:
    """点积 - C + SSE Intrinsics 实现"""
    lib = _get_lib()
    ptr_a, n_a, arr_a = _to_float_array(a)
    ptr_b, n_b, arr_b = _to_float_array(b)
    if n_a != n_b:
        raise ValueError(f"向量长度不匹配: {n_a} vs {n_b}")
    return lib._lib.c_simd_array_dot_product(ptr_a, ptr_b, n_a)


def c_simd_vector_add(a: Union[List[float], np.ndarray], 
                      b: Union[List[float], np.ndarray]) -> np.ndarray:
    """向量加法 - C + SSE Intrinsics 实现"""
    lib = _get_lib()
    ptr_a, n_a, arr_a = _to_float_array(a)
    ptr_b, n_b, arr_b = _to_float_array(b)
    if n_a != n_b:
        raise ValueError(f"向量长度不匹配: {n_a} vs {n_b}")
    result = np.zeros(n_a, dtype=np.float32)
    ptr_result = result.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    lib._lib.c_simd_array_add(ptr_a, ptr_b, ptr_result, n_a)
    return result


def c_simd_fast_sum(arr: Union[List[float], np.ndarray]) -> float:
    """快速求和 - C + SSE Intrinsics 实现"""
    lib = _get_lib()
    ptr, n, arr_copy = _to_float_array(arr)
    return lib._lib.c_simd_array_sum(ptr, n)


# =============================================================================
# 高级 API: Vector 类
# =============================================================================

class Vector:
    """
    向量类 - 提供面向对象的接口
    
    Example:
        >>> v1 = Vector([1, 2, 3])
        >>> v2 = Vector([4, 5, 6])
        >>> print(v1.dot(v2))
        32.0
        >>> print(v1 + v2)
        Vector([5., 7., 9.])
    """
    
    def __init__(self, data: Union[List[float], np.ndarray]):
        if isinstance(data, np.ndarray):
            self._data = data.astype(np.float32)
        else:
            self._data = np.array(data, dtype=np.float32)
    
    @property
    def data(self) -> np.ndarray:
        """获取底层 numpy 数组"""
        return self._data
    
    def __len__(self) -> int:
        return len(self._data)
    
    def __repr__(self) -> str:
        return f"Vector({self._data})"
    
    def __getitem__(self, index):
        return self._data[index]
    
    def __setitem__(self, index, value):
        self._data[index] = value
    
    def dot(self, other: 'Vector') -> float:
        """点积"""
        return dot_product(self._data, other._data)
    
    def __add__(self, other: 'Vector') -> 'Vector':
        """向量加法"""
        return Vector(vector_add(self._data, other._data))
    
    def __mul__(self, scalar: float) -> 'Vector':
        """标量乘法"""
        return Vector(vector_scale(self._data, scalar))
    
    def __rmul__(self, scalar: float) -> 'Vector':
        """标量乘法 (右乘)"""
        return self.__mul__(scalar)
    
    def sum(self) -> float:
        """求和"""
        return fast_sum(self._data)
    
    def norm(self) -> float:
        """计算范数"""
        return np.sqrt(self.dot(self))
    
    def normalize(self) -> 'Vector':
        """归一化 (返回新向量)"""
        n = self.norm()
        if n > 1e-10:
            return self * (1.0 / n)
        return Vector(self._data.copy())


# =============================================================================
# 模块初始化
# =============================================================================

__all__ = [
    'dot_product',
    'vector_add', 
    'vector_scale',
    'fast_sum',
    'mean',
    'variance',
    'std_dev',
    'get_version',
    'get_description',
    'Vector',
    # C 实现 (用于性能对比)
    'c_dot_product',
    'c_vector_add',
    'c_fast_sum',
    'c_simd_dot_product',
    'c_simd_vector_add',
    'c_simd_fast_sum',
]
