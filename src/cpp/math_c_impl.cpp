/**
 * @file math_c_impl.cpp
 * @brief C 实现的导出函数 (用于与汇编版本性能对比)
 */

#include "math_c_impl.h"
#include <stdlib.h>
#include <string.h>

extern "C" {

/* =============================================================================
 * 纯 C 实现 (无 SIMD 优化)
 * ============================================================================= */

float c_array_dot_product(const float* a, const float* b, size_t n) {
    return c_vector_dot_product(a, b, n);
}

void c_array_add(const float* a, const float* b, float* result, size_t n) {
    c_vector_add(a, b, result, n);
}

void c_array_scale(float* arr, float scalar, size_t n) {
    c_vector_scale(arr, scalar, n);
}

float c_array_sum(const float* arr, size_t n) {
    return c_fast_sum(arr, n);
}

/* =============================================================================
 * C + SSE Intrinsics 实现
 * ============================================================================= */

float c_simd_array_dot_product(const float* a, const float* b, size_t n) {
    return c_simd_vector_dot_product(a, b, n);
}

void c_simd_array_add(const float* a, const float* b, float* result, size_t n) {
    c_simd_vector_add(a, b, result, n);
}

void c_simd_array_scale(float* arr, float scalar, size_t n) {
    c_simd_vector_scale(arr, scalar, n);
}

float c_simd_array_sum(const float* arr, size_t n) {
    return c_simd_fast_sum(arr, n);
}

} // extern "C"
