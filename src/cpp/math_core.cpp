/**
 * @file math_core.cpp
 * @brief 核心数学运算库实现
 * 
 * C/C++ 逻辑层，调用汇编优化模块实现高性能计算
 */

#include "math_core.h"
#include <stdlib.h>
#include <string.h>
#include <math.h>

/* =============================================================================
 * 内存管理辅助函数
 * ============================================================================= */

void* aligned_malloc(size_t size, size_t alignment) {
    void* ptr = NULL;
    #if defined(_MSC_VER)
        ptr = _aligned_malloc(size, alignment);
    #else
        if (posix_memalign(&ptr, alignment, size) != 0) {
            return NULL;
        }
    #endif
    return ptr;
}

void aligned_free(void* ptr) {
    #if defined(_MSC_VER)
        _aligned_free(ptr);
    #else
        free(ptr);
    #endif
}

/* =============================================================================
 * 向量操作实现
 * ============================================================================= */

Vector* vector_create(size_t size) {
    Vector* vec = (Vector*)malloc(sizeof(Vector));
    if (!vec) return NULL;
    
    // 16字节对齐以支持 SIMD 操作
    vec->data = (float*)aligned_malloc(size * sizeof(float), 16);
    if (!vec->data) {
        free(vec);
        return NULL;
    }
    
    // 使用汇编优化的 memset 初始化为0
    asm_memset_fast(vec->data, 0, size * sizeof(float));
    
    vec->size = size;
    vec->capacity = size;
    
    return vec;
}

void vector_destroy(Vector* vec) {
    if (vec) {
        if (vec->data) {
            aligned_free(vec->data);
        }
        free(vec);
    }
}

int vector_resize(Vector* vec, size_t new_size) {
    if (!vec) return -1;
    
    if (new_size <= vec->capacity) {
        vec->size = new_size;
        return 0;
    }
    
    // 需要重新分配内存
    float* new_data = (float*)aligned_malloc(new_size * sizeof(float), 16);
    if (!new_data) return -1;
    
    // 复制旧数据
    memcpy(new_data, vec->data, vec->size * sizeof(float));
    
    // 初始化新增部分
    asm_memset_fast(new_data + vec->size, 0, (new_size - vec->size) * sizeof(float));
    
    aligned_free(vec->data);
    vec->data = new_data;
    vec->size = new_size;
    vec->capacity = new_size;
    
    return 0;
}

float vector_dot(const Vector* a, const Vector* b) {
    if (!a || !b || a->size != b->size) {
        return 0.0f;
    }
    // 调用汇编优化的点积实现
    return asm_vector_dot_product(a->data, b->data, a->size);
}

Vector* vector_add(const Vector* a, const Vector* b) {
    if (!a || !b || a->size != b->size) {
        return NULL;
    }
    
    Vector* result = vector_create(a->size);
    if (!result) return NULL;
    
    // 调用汇编优化的向量加法
    asm_vector_add(a->data, b->data, result->data, a->size);
    
    return result;
}

void vector_scale_inplace(Vector* vec, float scalar) {
    if (!vec || !vec->data) return;
    
    // 调用汇编优化的标量乘法
    asm_vector_scale(vec->data, scalar, vec->size);
}

float vector_sum(const Vector* vec) {
    if (!vec || !vec->data) return 0.0f;
    
    // 调用汇编优化的求和
    return asm_fast_sum(vec->data, vec->size);
}

float vector_norm(const Vector* vec) {
    if (!vec || !vec->data) return 0.0f;
    
    // 范数 = sqrt(向量与自身的点积)
    float dot = asm_vector_dot_product(vec->data, vec->data, vec->size);
    return sqrtf(dot);
}

void vector_normalize(Vector* vec) {
    if (!vec || !vec->data) return;
    
    float norm = vector_norm(vec);
    if (norm > 1e-10f) {
        asm_vector_scale(vec->data, 1.0f / norm, vec->size);
    }
}

/* =============================================================================
 * 矩阵操作实现
 * ============================================================================= */

Matrix* matrix_create(size_t rows, size_t cols) {
    Matrix* mat = (Matrix*)malloc(sizeof(Matrix));
    if (!mat) return NULL;
    
    mat->data = (float*)aligned_malloc(rows * cols * sizeof(float), 16);
    if (!mat->data) {
        free(mat);
        return NULL;
    }
    
    asm_memset_fast(mat->data, 0, rows * cols * sizeof(float));
    
    mat->rows = rows;
    mat->cols = cols;
    
    return mat;
}

void matrix_destroy(Matrix* mat) {
    if (mat) {
        if (mat->data) {
            aligned_free(mat->data);
        }
        free(mat);
    }
}

Matrix* matrix_multiply(const Matrix* a, const Matrix* b) {
    if (!a || !b || a->cols != b->rows) {
        return NULL;
    }
    
    Matrix* result = matrix_create(a->rows, b->cols);
    if (!result) return NULL;
    
    // 矩阵乘法 - 利用汇编优化的点积计算每个元素
    for (size_t i = 0; i < a->rows; i++) {
        for (size_t j = 0; j < b->cols; j++) {
            float sum = 0.0f;
            
            // 构建临时列向量用于点积计算
            // 对于小矩阵，直接循环更高效
            for (size_t k = 0; k < a->cols; k++) {
                sum += a->data[i * a->cols + k] * b->data[k * b->cols + j];
            }
            
            result->data[i * result->cols + j] = sum;
        }
    }
    
    return result;
}

Matrix* matrix_transpose(const Matrix* mat) {
    if (!mat) return NULL;
    
    Matrix* result = matrix_create(mat->cols, mat->rows);
    if (!result) return NULL;
    
    for (size_t i = 0; i < mat->rows; i++) {
        for (size_t j = 0; j < mat->cols; j++) {
            result->data[j * result->cols + i] = mat->data[i * mat->cols + j];
        }
    }
    
    return result;
}

void matrix_scale_inplace(Matrix* mat, float scalar) {
    if (!mat || !mat->data) return;
    
    size_t total = mat->rows * mat->cols;
    asm_vector_scale(mat->data, scalar, total);
}

/* =============================================================================
 * 统计函数实现
 * ============================================================================= */

float stats_mean(const float* data, size_t n) {
    if (!data || n == 0) return 0.0f;
    
    float sum = asm_fast_sum(data, n);
    return sum / (float)n;
}

float stats_variance(const float* data, size_t n) {
    if (!data || n <= 1) return 0.0f;
    
    float mean = stats_mean(data, n);
    
    // 计算方差: sum((x - mean)^2) / (n - 1)
    float sum_sq = 0.0f;
    for (size_t i = 0; i < n; i++) {
        float diff = data[i] - mean;
        sum_sq += diff * diff;
    }
    
    return sum_sq / (float)(n - 1);
}

float stats_std_dev(const float* data, size_t n) {
    return sqrtf(stats_variance(data, n));
}
