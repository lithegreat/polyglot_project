/**
 * @file exports.cpp
 * @brief 共享库导出接口
 * 
 * 提供稳定的 C ABI 接口供 Python 调用
 */

#include "math_core.h"
#include <stdlib.h>
#include <string.h>

// 确保 C 链接和符号导出
extern "C" {

/* =============================================================================
 * 简单数组操作 (直接暴露汇编函数)
 * ============================================================================= */

/**
 * @brief 计算两个浮点数组的点积
 */
float array_dot_product(const float* a, const float* b, size_t n) {
    return asm_vector_dot_product(a, b, n);
}

/**
 * @brief 向量加法
 */
void array_add(const float* a, const float* b, float* result, size_t n) {
    asm_vector_add(a, b, result, n);
}

/**
 * @brief 向量标量乘法
 */
void array_scale(float* arr, float scalar, size_t n) {
    asm_vector_scale(arr, scalar, n);
}

/**
 * @brief 数组求和
 */
float array_sum(const float* arr, size_t n) {
    return asm_fast_sum(arr, n);
}

/* =============================================================================
 * Vector 对象操作
 * ============================================================================= */

/**
 * @brief 创建向量
 */
Vector* api_vector_create(size_t size) {
    return vector_create(size);
}

/**
 * @brief 销毁向量
 */
void api_vector_destroy(Vector* vec) {
    vector_destroy(vec);
}

/**
 * @brief 获取向量大小
 */
size_t api_vector_size(const Vector* vec) {
    return vec ? vec->size : 0;
}

/**
 * @brief 获取向量数据指针
 */
float* api_vector_data(Vector* vec) {
    return vec ? vec->data : NULL;
}

/**
 * @brief 设置向量元素
 */
void api_vector_set(Vector* vec, size_t index, float value) {
    if (vec && index < vec->size) {
        vec->data[index] = value;
    }
}

/**
 * @brief 获取向量元素
 */
float api_vector_get(const Vector* vec, size_t index) {
    if (vec && index < vec->size) {
        return vec->data[index];
    }
    return 0.0f;
}

/**
 * @brief 从数组创建向量
 */
Vector* api_vector_from_array(const float* arr, size_t n) {
    Vector* vec = vector_create(n);
    if (vec && arr) {
        memcpy(vec->data, arr, n * sizeof(float));
    }
    return vec;
}

/**
 * @brief 向量点积
 */
float api_vector_dot(const Vector* a, const Vector* b) {
    return vector_dot(a, b);
}

/**
 * @brief 向量加法 (返回新向量)
 */
Vector* api_vector_add(const Vector* a, const Vector* b) {
    return vector_add(a, b);
}

/**
 * @brief 向量标量乘法 (原地)
 */
void api_vector_scale(Vector* vec, float scalar) {
    vector_scale_inplace(vec, scalar);
}

/**
 * @brief 向量求和
 */
float api_vector_sum(const Vector* vec) {
    return vector_sum(vec);
}

/**
 * @brief 向量范数
 */
float api_vector_norm(const Vector* vec) {
    return vector_norm(vec);
}

/**
 * @brief 向量归一化 (原地)
 */
void api_vector_normalize(Vector* vec) {
    vector_normalize(vec);
}

/* =============================================================================
 * Matrix 对象操作
 * ============================================================================= */

/**
 * @brief 创建矩阵
 */
Matrix* api_matrix_create(size_t rows, size_t cols) {
    return matrix_create(rows, cols);
}

/**
 * @brief 销毁矩阵
 */
void api_matrix_destroy(Matrix* mat) {
    matrix_destroy(mat);
}

/**
 * @brief 获取矩阵行数
 */
size_t api_matrix_rows(const Matrix* mat) {
    return mat ? mat->rows : 0;
}

/**
 * @brief 获取矩阵列数
 */
size_t api_matrix_cols(const Matrix* mat) {
    return mat ? mat->cols : 0;
}

/**
 * @brief 获取矩阵数据指针
 */
float* api_matrix_data(Matrix* mat) {
    return mat ? mat->data : NULL;
}

/**
 * @brief 设置矩阵元素
 */
void api_matrix_set(Matrix* mat, size_t row, size_t col, float value) {
    if (mat && row < mat->rows && col < mat->cols) {
        mat->data[row * mat->cols + col] = value;
    }
}

/**
 * @brief 获取矩阵元素
 */
float api_matrix_get(const Matrix* mat, size_t row, size_t col) {
    if (mat && row < mat->rows && col < mat->cols) {
        return mat->data[row * mat->cols + col];
    }
    return 0.0f;
}

/**
 * @brief 从数组创建矩阵
 */
Matrix* api_matrix_from_array(const float* arr, size_t rows, size_t cols) {
    Matrix* mat = matrix_create(rows, cols);
    if (mat && arr) {
        memcpy(mat->data, arr, rows * cols * sizeof(float));
    }
    return mat;
}

/**
 * @brief 矩阵乘法
 */
Matrix* api_matrix_multiply(const Matrix* a, const Matrix* b) {
    return matrix_multiply(a, b);
}

/**
 * @brief 矩阵转置
 */
Matrix* api_matrix_transpose(const Matrix* mat) {
    return matrix_transpose(mat);
}

/**
 * @brief 矩阵标量乘法 (原地)
 */
void api_matrix_scale(Matrix* mat, float scalar) {
    matrix_scale_inplace(mat, scalar);
}

/* =============================================================================
 * 统计函数
 * ============================================================================= */

/**
 * @brief 计算平均值
 */
float api_stats_mean(const float* data, size_t n) {
    return stats_mean(data, n);
}

/**
 * @brief 计算方差
 */
float api_stats_variance(const float* data, size_t n) {
    return stats_variance(data, n);
}

/**
 * @brief 计算标准差
 */
float api_stats_std_dev(const float* data, size_t n) {
    return stats_std_dev(data, n);
}

/* =============================================================================
 * 版本信息
 * ============================================================================= */

/**
 * @brief 获取库版本
 */
const char* api_get_version(void) {
    return "1.0.0";
}

/**
 * @brief 获取库描述
 */
const char* api_get_description(void) {
    return "Polyglot Math Library - Python/C++/Assembly hybrid";
}

} // extern "C"
