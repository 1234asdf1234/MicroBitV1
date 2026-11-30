cmake_minimum_required(VERSION 3.10)

if(NOT CMAKE_TOOLCHAIN_FILE)
    set(CMAKE_TOOLCHAIN_FILE "${CMAKE_CURRENT_LIST_DIR}/build/bbc-microbit-classic-gcc/toolchain.cmake" CACHE FILEPATH "Micro:bit target toolchain")
endif()

project(PAO_MICROBITV1)

include("${CMAKE_CURRENT_LIST_DIR}/build/bbc-microbit-classic-gcc/CMakeLists.txt")

target_include_directories(microbitv1template SYSTEM PRIVATE
    "${CMAKE_CURRENT_LIST_DIR}/yotta_modules/ble"
    "${CMAKE_CURRENT_LIST_DIR}/yotta_modules/ble-nrf51822"
    "${CMAKE_CURRENT_LIST_DIR}/yotta_modules/ble-nrf51822/source/btle"
    "${CMAKE_CURRENT_LIST_DIR}/yotta_modules/ble-nrf51822/source/btle/custom"
    "${CMAKE_CURRENT_LIST_DIR}/yotta_modules/ble-nrf51822/source/common"
)

target_sources(microbitv1template PRIVATE
    "${CMAKE_CURRENT_LIST_DIR}/cmake/newlib_syscalls.c"
)