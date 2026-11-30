set(CMAKE_HOST_SYSTEM "Windows-10.0.26200")
set(CMAKE_HOST_SYSTEM_NAME "Windows")
set(CMAKE_HOST_SYSTEM_VERSION "10.0.26200")
set(CMAKE_HOST_SYSTEM_PROCESSOR "AMD64")

set(_CMAKE_INPUT_TOOLCHAIN_FILE [==[C:/Users/97002/Documents/MicroBitV1/MicroBitV1Template/build/bbc-microbit-classic-gcc/toolchain.cmake]==])
set(_CMAKE_SYSTEM_TOOLCHAIN_FILE "C:/Users/97002/Documents/MicroBitV1/MicroBitV1Template/build/bbc-microbit-classic-gcc/toolchain.cmake")
include("${_CMAKE_SYSTEM_TOOLCHAIN_FILE}")

set(CMAKE_SYSTEM "mbedOS-1")
set(CMAKE_SYSTEM_NAME "mbedOS")
set(CMAKE_SYSTEM_VERSION "1")
set(CMAKE_SYSTEM_PROCESSOR "armv7-m")

set(CMAKE_CROSSCOMPILING "TRUE")

set(CMAKE_SYSTEM_LOADED 1)
