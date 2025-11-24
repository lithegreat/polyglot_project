/**
 * @file math_core.h
 * @brief 核心数学运算库头文件
 * 
 * 提供高性能数学运算的 C/C++ 接口，底层调用汇编优化的实现
 */

#ifndef MATH_CORE_H
#define MATH_CORE_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* =============================================================================
 * 汇编实现的函数声明 (来自 fast_math.asm)
 * ============================================================================= */

/**
 * @brief 计算两个浮点向量的点积 (汇编 SIMD 优化)
 * @param a 第一个向量
 * @param b 第二个向量
 * @param n 向量长度
 * @return 点积结果
 */
extern float asm_vector_dot_product(const float* a, const float* b, size_t n);

/**
 * @brief 向量加法 result[i] = a[i] + b[i] (汇编 SIMD 优化)
 * @param a 第一个向量
 * @param b 第二个向量
 * @param result 结果向量
 * @param n 向量长度
 */
extern void asm_vector_add(const float* a, const float* b, float* result, size_t n);

/**
 * @brief 向量标量乘法 vec[i] *= scalar (汇编 SIMD 优化)
 * @param vec 向量 (原地修改)
 * @param scalar 标量值
 * @param n 向量长度
 */
extern void asm_vector_scale(float* vec, float scalar, size_t n);

/**
 * @brief 快速计算数组元素之和 (汇编 SIMD 优化)
 * @param arr 数组
 * @param n 数组长度
 * @return 元素总和
 */
extern float asm_fast_sum(const float* arr, size_t n);

/**
 * @brief 快速内存填充 (汇编优化)
 * @param dest 目标地址
 * @param value 填充值 (字节)
 * @param n 字节数
 */
extern void asm_memset_fast(void* dest, int value, size_t n);


/* =============================================================================
 * C/C++ 高级 API
 * ============================================================================= */

/**
 * @brief 向量结构体
 */
typedef struct {
    float* data;
    size_t size;
    size_t capacity;
} Vector;

/**
 * @brief 矩阵结构体
 */
typedef struct {
    float* data;
    size_t rows;
    size_t cols;
} Matrix;

/* 向量操作 */
Vector* vector_create(size_t size);
void vector_destroy(Vector* vec);
int vector_resize(Vector* vec, size_t new_size);
float vector_dot(const Vector* a, const Vector* b);
Vector* vector_add(const Vector* a, const Vector* b);
void vector_scale_inplace(Vector* vec, float scalar);
float vector_sum(const Vector* vec);
float vector_norm(const Vector* vec);
void vector_normalize(Vector* vec);

/* 矩阵操作 */
Matrix* matrix_create(size_t rows, size_t cols);
void matrix_destroy(Matrix* mat);
Matrix* matrix_multiply(const Matrix* a, const Matrix* b);
Matrix* matrix_transpose(const Matrix* mat);
void matrix_scale_inplace(Matrix* mat, float scalar);

/* 统计函数 */
float stats_mean(const float* data, size_t n);
float stats_variance(const float* data, size_t n);
float stats_std_dev(const float* data, size_t n);

/* 实用工具 */
void* aligned_malloc(size_t size, size_t alignment);
void aligned_free(void* ptr);

#ifdef __cplusplus
}
#endif

#endif /* MATH_CORE_H */
