/**
 * @file math_c_impl.h
 * @brief 纯 C 实现的数学运算 (用于与汇编版本性能对比)
 */

#ifndef MATH_C_IMPL_H
#define MATH_C_IMPL_H

#include <stddef.h>
#include <stdint.h>
#include <string.h>

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief 计算两个浮点向量的点积 (纯 C 实现)
 */
static inline float c_vector_dot_product(const float* a, const float* b, size_t n) {
    float sum = 0.0f;
    for (size_t i = 0; i < n; i++) {
        sum += a[i] * b[i];
    }
    return sum;
}

/**
 * @brief 向量加法 (纯 C 实现)
 */
static inline void c_vector_add(const float* a, const float* b, float* result, size_t n) {
    for (size_t i = 0; i < n; i++) {
        result[i] = a[i] + b[i];
    }
}

/**
 * @brief 向量标量乘法 (纯 C 实现)
 */
static inline void c_vector_scale(float* vec, float scalar, size_t n) {
    for (size_t i = 0; i < n; i++) {
        vec[i] *= scalar;
    }
}

/**
 * @brief 快速数组求和 (纯 C 实现)
 */
static inline float c_fast_sum(const float* arr, size_t n) {
    float sum = 0.0f;
    for (size_t i = 0; i < n; i++) {
        sum += arr[i];
    }
    return sum;
}

/**
 * @brief 快速内存填充 (纯 C 实现)
 */
static inline void c_memset_fast(void* dest, int value, size_t n) {
    memset(dest, value, n);
}

/* =============================================================================
 * 手动 SIMD 优化版本 (使用 GCC/Clang 内置向量扩展)
 * ============================================================================= */

#if defined(__SSE__) || defined(__SSE2__)
#include <xmmintrin.h>
#include <emmintrin.h>

/**
 * @brief 计算两个浮点向量的点积 (C + SSE intrinsics)
 */
static inline float c_simd_vector_dot_product(const float* a, const float* b, size_t n) {
    float sum = 0.0f;
    size_t i = 0;
    
    // SIMD 部分 (每次处理 4 个 float)
    if (n >= 4) {
        __m128 acc = _mm_setzero_ps();
        
        for (; i + 4 <= n; i += 4) {
            __m128 va = _mm_loadu_ps(&a[i]);
            __m128 vb = _mm_loadu_ps(&b[i]);
            __m128 prod = _mm_mul_ps(va, vb);
            acc = _mm_add_ps(acc, prod);
        }
        
        // 水平求和
        __m128 shuf = _mm_shuffle_ps(acc, acc, _MM_SHUFFLE(2, 3, 0, 1));
        __m128 sums = _mm_add_ps(acc, shuf);
        shuf = _mm_movehl_ps(shuf, sums);
        sums = _mm_add_ss(sums, shuf);
        sum = _mm_cvtss_f32(sums);
    }
    
    // 处理剩余元素
    for (; i < n; i++) {
        sum += a[i] * b[i];
    }
    
    return sum;
}

/**
 * @brief 向量加法 (C + SSE intrinsics)
 */
static inline void c_simd_vector_add(const float* a, const float* b, float* result, size_t n) {
    size_t i = 0;
    
    // SIMD 部分
    for (; i + 4 <= n; i += 4) {
        __m128 va = _mm_loadu_ps(&a[i]);
        __m128 vb = _mm_loadu_ps(&b[i]);
        __m128 vr = _mm_add_ps(va, vb);
        _mm_storeu_ps(&result[i], vr);
    }
    
    // 处理剩余元素
    for (; i < n; i++) {
        result[i] = a[i] + b[i];
    }
}

/**
 * @brief 向量标量乘法 (C + SSE intrinsics)
 */
static inline void c_simd_vector_scale(float* vec, float scalar, size_t n) {
    size_t i = 0;
    __m128 vs = _mm_set1_ps(scalar);
    
    // SIMD 部分
    for (; i + 4 <= n; i += 4) {
        __m128 vv = _mm_loadu_ps(&vec[i]);
        __m128 vr = _mm_mul_ps(vv, vs);
        _mm_storeu_ps(&vec[i], vr);
    }
    
    // 处理剩余元素
    for (; i < n; i++) {
        vec[i] *= scalar;
    }
}

/**
 * @brief 快速数组求和 (C + SSE intrinsics)
 */
static inline float c_simd_fast_sum(const float* arr, size_t n) {
    float sum = 0.0f;
    size_t i = 0;
    
    // SIMD 部分
    if (n >= 4) {
        __m128 acc = _mm_setzero_ps();
        
        for (; i + 4 <= n; i += 4) {
            __m128 v = _mm_loadu_ps(&arr[i]);
            acc = _mm_add_ps(acc, v);
        }
        
        // 水平求和
        __m128 shuf = _mm_shuffle_ps(acc, acc, _MM_SHUFFLE(2, 3, 0, 1));
        __m128 sums = _mm_add_ps(acc, shuf);
        shuf = _mm_movehl_ps(shuf, sums);
        sums = _mm_add_ss(sums, shuf);
        sum = _mm_cvtss_f32(sums);
    }
    
    // 处理剩余元素
    for (; i < n; i++) {
        sum += arr[i];
    }
    
    return sum;
}

#else
// 如果不支持 SSE，使用纯 C 版本
#define c_simd_vector_dot_product c_vector_dot_product
#define c_simd_vector_add c_vector_add
#define c_simd_vector_scale c_vector_scale
#define c_simd_fast_sum c_fast_sum
#endif

#ifdef __cplusplus
}
#endif

#endif /* MATH_C_IMPL_H */
