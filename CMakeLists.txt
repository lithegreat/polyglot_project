# =============================================================================
# Polyglot Math Library - CMake 构建系统
# Python + C/C++ + Assembly 多语言项目
# =============================================================================

cmake_minimum_required(VERSION 3.16)
project(polyglot_math 
    VERSION 1.0.0
    DESCRIPTION "Multi-language math library with Python/C++/Assembly"
    LANGUAGES C CXX
)

# =============================================================================
# 编译选项
# =============================================================================

set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

# 编译警告
add_compile_options(-Wall -Wextra)

# 优化级别
if(NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release)
endif()

if(CMAKE_BUILD_TYPE STREQUAL "Debug")
    add_compile_options(-g -O0 -DDEBUG)
else()
    add_compile_options(-O2)
endif()

# =============================================================================
# NASM 汇编器配置
# =============================================================================

# 查找 NASM
find_program(NASM_EXECUTABLE nasm)
if(NOT NASM_EXECUTABLE)
    message(FATAL_ERROR 
        "NASM assembler not found!\n"
        "Please install NASM:\n"
        "  Ubuntu/Debian: sudo apt install nasm\n"
        "  Fedora/RHEL:   sudo dnf install nasm\n"
        "  Arch Linux:    sudo pacman -S nasm\n"
        "  macOS:         brew install nasm"
    )
endif()
message(STATUS "Found NASM: ${NASM_EXECUTABLE}")

# 汇编源文件
set(ASM_SOURCES
    ${CMAKE_CURRENT_SOURCE_DIR}/src/asm/fast_math.asm
)

# 汇编输出目录
set(ASM_OUTPUT_DIR ${CMAKE_CURRENT_BINARY_DIR}/asm_obj)
file(MAKE_DIRECTORY ${ASM_OUTPUT_DIR})

# 手动编译汇编文件
set(ASM_OBJECTS "")
foreach(ASM_FILE ${ASM_SOURCES})
    get_filename_component(ASM_NAME ${ASM_FILE} NAME_WE)
    set(ASM_OBJ ${ASM_OUTPUT_DIR}/${ASM_NAME}.o)
    
    add_custom_command(
        OUTPUT ${ASM_OBJ}
        COMMAND ${NASM_EXECUTABLE} -f elf64 -g -o ${ASM_OBJ} ${ASM_FILE}
        DEPENDS ${ASM_FILE}
        COMMENT "Assembling ${ASM_NAME}.asm"
        VERBATIM
    )
    
    list(APPEND ASM_OBJECTS ${ASM_OBJ})
endforeach()

# 创建汇编对象的自定义目标
add_custom_target(asm_objects DEPENDS ${ASM_OBJECTS})

# =============================================================================
# 源文件
# =============================================================================

# C++ 源文件
set(CPP_SOURCES
    src/cpp/math_core.cpp
    src/cpp/exports.cpp
    src/cpp/math_c_impl.cpp
)

# =============================================================================
# 构建共享库
# =============================================================================

add_library(polyglot_math SHARED
    ${CPP_SOURCES}
    ${ASM_OBJECTS}
)

# 确保汇编对象先编译
add_dependencies(polyglot_math asm_objects)

# 链接汇编对象
target_sources(polyglot_math PRIVATE ${ASM_OBJECTS})

target_include_directories(polyglot_math
    PUBLIC
        $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
        $<INSTALL_INTERFACE:include>
)

target_link_libraries(polyglot_math
    PRIVATE
        m  # 数学库
)

# 设置库版本
set_target_properties(polyglot_math PROPERTIES
    VERSION ${PROJECT_VERSION}
    SOVERSION 1
    OUTPUT_NAME polyglot_math
)

# =============================================================================
# 安装配置
# =============================================================================

include(GNUInstallDirs)

install(TARGETS polyglot_math
    LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
    ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR}
    RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR}
)

install(DIRECTORY include/
    DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}/polyglot_math
    FILES_MATCHING PATTERN "*.h"
)

# =============================================================================
# 自定义目标
# =============================================================================

# 查找 Python (优先使用 venv)
set(VENV_PYTHON "${CMAKE_CURRENT_SOURCE_DIR}/.venv/bin/python")
if(EXISTS ${VENV_PYTHON})
    set(PYTHON_EXECUTABLE ${VENV_PYTHON})
    message(STATUS "Using venv Python: ${PYTHON_EXECUTABLE}")
else()
    find_package(Python3 COMPONENTS Interpreter)
    set(PYTHON_EXECUTABLE ${Python3_EXECUTABLE})
    message(STATUS "Using system Python: ${PYTHON_EXECUTABLE}")
    message(WARNING "Consider creating a venv: python3 -m venv .venv && source .venv/bin/activate && pip install numpy")
endif()

# 测试目标
add_custom_target(test-quick
    COMMAND ${CMAKE_COMMAND} -E env 
        PYTHONPATH=${CMAKE_CURRENT_SOURCE_DIR}/src/python
        ${PYTHON_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_basic.py
    DEPENDS polyglot_math
    WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}
    COMMENT "Running quick tests..."
)

# 基准测试目标
add_custom_target(benchmark
    COMMAND ${CMAKE_COMMAND} -E env
        PYTHONPATH=${CMAKE_CURRENT_SOURCE_DIR}/src/python
        ${PYTHON_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/benchmark.py
    DEPENDS polyglot_math
    WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}
    COMMENT "Running benchmark..."
)

# 运行示例目标
add_custom_target(run-example
    COMMAND ${CMAKE_COMMAND} -E env
        PYTHONPATH=${CMAKE_CURRENT_SOURCE_DIR}/src/python
        ${PYTHON_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/example.py
    DEPENDS polyglot_math
    WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}
    COMMENT "Running example..."
)

# =============================================================================
# 打印配置信息
# =============================================================================

message(STATUS "")
message(STATUS "Polyglot Math Library Configuration:")
message(STATUS "  Version:        ${PROJECT_VERSION}")
message(STATUS "  Build type:     ${CMAKE_BUILD_TYPE}")
message(STATUS "  C Compiler:     ${CMAKE_C_COMPILER}")
message(STATUS "  C++ Compiler:   ${CMAKE_CXX_COMPILER}")
message(STATUS "  NASM:           ${NASM_EXECUTABLE}")
message(STATUS "  Python:         ${PYTHON_EXECUTABLE}")
message(STATUS "  Install prefix: ${CMAKE_INSTALL_PREFIX}")
message(STATUS "")
