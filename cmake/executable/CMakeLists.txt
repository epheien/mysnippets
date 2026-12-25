cmake_minimum_required(VERSION 3.15)
project(demo VERSION 0.0.1 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
set(CMAKE_VERBOSE_MAKEFILE ON) # 打印详细的编译命令, 建议无脑打开以便核对

find_package(Git QUIET)
set(GIT_COMMIT_HASH "unknown")
if(Git_FOUND)
    execute_process(
        COMMAND "${GIT_EXECUTABLE}" rev-parse --short HEAD
        WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}"
        RESULT_VARIABLE git_result
        OUTPUT_VARIABLE git_hash
        OUTPUT_STRIP_TRAILING_WHITESPACE
        ERROR_QUIET
    )
    if(git_result STREQUAL "0" AND NOT git_hash STREQUAL "")
        set(GIT_COMMIT_HASH "${git_hash}")
    endif()
endif()

# 版本信息
string(TIMESTAMP COMPILE_DATE "%Y-%m-%d")
configure_file(
    ${CMAKE_CURRENT_SOURCE_DIR}/include/version.h.in
    ${CMAKE_CURRENT_BINARY_DIR}/generated/version.h
)

add_compile_options(-Wall)
# 把 build/ 目录添加进模块搜索路径, 以支持 find_package 直接从 build/ 能查找成功
list(APPEND CMAKE_MODULE_PATH ${CMAKE_BINARY_DIR})
list(APPEND CMAKE_PREFIX_PATH ${CMAKE_BINARY_DIR})

option(BUILD_TESTS "build unit tests" OFF)
option(BUILD_BENCHMARKS "build benchmarks" OFF)

find_package(spdlog REQUIRED)
find_package(CLI11 REQUIRED)

set(COMMON_INCLUDE_DIRS
    ${CMAKE_CURRENT_SOURCE_DIR}/include
    ${CMAKE_CURRENT_BINARY_DIR}/generated
    ${spdlog_INCLUDE_DIR}
    ${CLI11_INCLUDE_DIR}
)
set(PRIVATE_INCLUDE_DIR ${CMAKE_CURRENT_SOURCE_DIR}/src)

aux_source_directory(${CMAKE_CURRENT_SOURCE_DIR}/src SRCS)
add_executable(${PROJECT_NAME} ${SRCS})

target_include_directories(${PROJECT_NAME} PRIVATE ${COMMON_INCLUDE_DIRS})

set(COMMON_LINK_LIBRARIES
    spdlog::spdlog
    CLI11::CLI11
)
target_link_libraries(${PROJECT_NAME} ${COMMON_LINK_LIBRARIES})

# 以下用于单元测试和性能测试
# usage: add_unit_test(test_xxx, src0, src1, ...)
macro(add_unit_test name)
    set(sources ${ARGN})
    set(prefixed_sources)
    # 遍历每个源文件，并添加前缀路径
    foreach(source IN LISTS sources)
        list(APPEND prefixed_sources ${CMAKE_CURRENT_SOURCE_DIR}/${source})
    endforeach()
    message(STATUS "add_unit_test(${name} ${prefixed_sources})")

    add_executable(${name} ${prefixed_sources})
    target_include_directories(${name} PRIVATE ${COMMON_INCLUDE_DIRS})
    target_link_libraries(
        ${name}
        GTest::gtest
        GTest::gtest_main
        spdlog::spdlog
    )
endmacro()

if(BUILD_TESTS)
    find_package(GTest REQUIRED)
    enable_testing()
    include(GoogleTest)
    add_unit_test(test_demo tests/demo.cpp)
    # 仅对 GTest 目标启用自动发现，避免在构建时执行其他测试程序
    gtest_discover_tests(test_demo)
    add_test(NAME cli.version COMMAND ${PROJECT_NAME} --version)
    add_test(NAME cli.example COMMAND ${PROJECT_NAME} sample)
endif()

macro(add_benchmark name)
    set(sources ${ARGN})
    set(prefixed_sources)
    # 遍历每个源文件，并添加前缀路径
    foreach(source IN LISTS sources)
        list(APPEND prefixed_sources ${CMAKE_CURRENT_SOURCE_DIR}/${source})
    endforeach()
    message(STATUS "add_benchmark(${name} ${prefixed_sources})")

    add_executable(${name} ${prefixed_sources})
    target_include_directories(${name}
        PRIVATE ${COMMON_INCLUDE_DIRS}
        #PRIVATE ${GTest_INCLUDE_DIR}
    )
    target_link_libraries(
        ${name}
        benchmark::benchmark
        spdlog::spdlog
    )
endmacro()

if(BUILD_BENCHMARKS)
    find_package(benchmark REQUIRED)
    add_benchmark(benchmark_demo benchmarks/demo.cpp)
endif()
