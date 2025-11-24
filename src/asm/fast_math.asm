; =============================================================================
; fast_math.asm - 高性能数学运算模块 (x86_64 Linux System V ABI)
; 使用 SIMD 指令集优化的数学运算
; =============================================================================

section .data
    align 16
    ; 用于 SIMD 运算的常量
    one_vec:    dd 1.0, 1.0, 1.0, 1.0
    half_vec:   dd 0.5, 0.5, 0.5, 0.5

section .text
    global asm_vector_dot_product
    global asm_vector_add
    global asm_vector_scale
    global asm_fast_sum
    global asm_memset_fast

; =============================================================================
; float asm_vector_dot_product(const float* a, const float* b, size_t n)
; 计算两个浮点向量的点积 (使用 SSE 优化)
; 参数: rdi = a (float*), rsi = b (float*), rdx = n (size_t)
; 返回: xmm0 = 点积结果
; =============================================================================
asm_vector_dot_product:
    push rbp
    mov rbp, rsp
    
    ; 初始化累加器
    xorps xmm0, xmm0              ; xmm0 = 0 (累加器)
    
    ; 检查是否有足够元素进行 SIMD 处理
    cmp rdx, 4
    jl .dot_scalar_loop
    
    ; 计算可以进行 SIMD 处理的元素数量
    mov rcx, rdx
    shr rcx, 2                    ; rcx = n / 4 (每次处理4个float)
    
.dot_simd_loop:
    movups xmm1, [rdi]            ; 加载 a[i:i+4]
    movups xmm2, [rsi]            ; 加载 b[i:i+4]
    mulps xmm1, xmm2              ; xmm1 = a * b
    addps xmm0, xmm1              ; 累加
    
    add rdi, 16                   ; 移动指针 (4 * sizeof(float))
    add rsi, 16
    dec rcx
    jnz .dot_simd_loop
    
    ; 水平求和 xmm0 中的4个float
    haddps xmm0, xmm0
    haddps xmm0, xmm0
    
    ; 处理剩余元素
    and rdx, 3                    ; rdx = n % 4
    jz .dot_done
    
.dot_scalar_loop:
    movss xmm1, [rdi]
    mulss xmm1, [rsi]
    addss xmm0, xmm1
    add rdi, 4
    add rsi, 4
    dec rdx
    jnz .dot_scalar_loop
    
.dot_done:
    pop rbp
    ret

; =============================================================================
; void asm_vector_add(const float* a, const float* b, float* result, size_t n)
; 向量加法 result[i] = a[i] + b[i]
; 参数: rdi = a, rsi = b, rdx = result, rcx = n
; =============================================================================
asm_vector_add:
    push rbp
    mov rbp, rsp
    
    ; 检查元素数量
    test rcx, rcx
    jz .add_done
    
    ; 计算 SIMD 循环次数
    mov r8, rcx
    shr r8, 2                     ; r8 = n / 4
    jz .add_scalar_start
    
.add_simd_loop:
    movups xmm0, [rdi]            ; 加载 a[i:i+4]
    movups xmm1, [rsi]            ; 加载 b[i:i+4]
    addps xmm0, xmm1              ; 向量加法
    movups [rdx], xmm0            ; 存储结果
    
    add rdi, 16
    add rsi, 16
    add rdx, 16
    dec r8
    jnz .add_simd_loop
    
.add_scalar_start:
    and rcx, 3                    ; rcx = n % 4
    jz .add_done
    
.add_scalar_loop:
    movss xmm0, [rdi]
    addss xmm0, [rsi]
    movss [rdx], xmm0
    add rdi, 4
    add rsi, 4
    add rdx, 4
    dec rcx
    jnz .add_scalar_loop
    
.add_done:
    pop rbp
    ret

; =============================================================================
; void asm_vector_scale(float* vec, float scalar, size_t n)
; 向量标量乘法 vec[i] *= scalar
; 参数: rdi = vec, xmm0 = scalar, rsi = n
; =============================================================================
asm_vector_scale:
    push rbp
    mov rbp, rsp
    
    test rsi, rsi
    jz .scale_done
    
    ; 将标量广播到 xmm1 的所有位置
    shufps xmm0, xmm0, 0          ; xmm0 = [scalar, scalar, scalar, scalar]
    
    ; 计算 SIMD 循环次数
    mov rcx, rsi
    shr rcx, 2
    jz .scale_scalar_start
    
.scale_simd_loop:
    movups xmm1, [rdi]
    mulps xmm1, xmm0
    movups [rdi], xmm1
    add rdi, 16
    dec rcx
    jnz .scale_simd_loop
    
.scale_scalar_start:
    and rsi, 3
    jz .scale_done
    
.scale_scalar_loop:
    movss xmm1, [rdi]
    mulss xmm1, xmm0
    movss [rdi], xmm1
    add rdi, 4
    dec rsi
    jnz .scale_scalar_loop
    
.scale_done:
    pop rbp
    ret

; =============================================================================
; float asm_fast_sum(const float* arr, size_t n)
; 快速计算数组元素之和
; 参数: rdi = arr, rsi = n
; 返回: xmm0 = 总和
; =============================================================================
asm_fast_sum:
    push rbp
    mov rbp, rsp
    
    xorps xmm0, xmm0              ; 累加器清零
    
    test rsi, rsi
    jz .sum_done
    
    ; SIMD 循环
    mov rcx, rsi
    shr rcx, 2
    jz .sum_scalar_start
    
.sum_simd_loop:
    movups xmm1, [rdi]
    addps xmm0, xmm1
    add rdi, 16
    dec rcx
    jnz .sum_simd_loop
    
    ; 水平求和
    haddps xmm0, xmm0
    haddps xmm0, xmm0
    
.sum_scalar_start:
    and rsi, 3
    jz .sum_done
    
.sum_scalar_loop:
    addss xmm0, [rdi]
    add rdi, 4
    dec rsi
    jnz .sum_scalar_loop
    
.sum_done:
    pop rbp
    ret

; =============================================================================
; void asm_memset_fast(void* dest, int value, size_t n)
; 快速内存填充 (64位对齐优化)
; 参数: rdi = dest, rsi = value (byte), rdx = n (bytes)
; =============================================================================
asm_memset_fast:
    push rbp
    mov rbp, rsp
    
    test rdx, rdx
    jz .memset_done
    
    ; 将 value 扩展到 64 位
    movzx eax, sil                ; al = value (低8位)
    mov ah, al                    ; ax = value | value
    mov ecx, eax
    shl ecx, 16
    or eax, ecx                   ; eax = 4 bytes of value
    mov rcx, rax
    shl rcx, 32
    or rax, rcx                   ; rax = 8 bytes of value
    
    ; 计算 8 字节循环次数
    mov rcx, rdx
    shr rcx, 3                    ; rcx = n / 8
    jz .memset_byte_start
    
.memset_qword_loop:
    mov [rdi], rax
    add rdi, 8
    dec rcx
    jnz .memset_qword_loop
    
.memset_byte_start:
    and rdx, 7                    ; rdx = n % 8
    jz .memset_done
    
.memset_byte_loop:
    mov [rdi], al
    inc rdi
    dec rdx
    jnz .memset_byte_loop
    
.memset_done:
    pop rbp
    ret
