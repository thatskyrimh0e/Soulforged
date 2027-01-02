cmake_minimum_required(VERSION 3.24)
project(EmbersAndEmbraces VERSION 1.0.1 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# CommonLibSSE-NG: https://github.com/alandtse/CommonLibVR, branch ng, tag v22.8.0
set(COMMONLIB_DIR "${CMAKE_CURRENT_SOURCE_DIR}/extern/CommonLibSSE" CACHE PATH "Checkout of CommonLibSSE-NG")
set(BUILD_TESTS OFF CACHE BOOL "" FORCE)
add_subdirectory("${COMMONLIB_DIR}" CommonLibSSE EXCLUDE_FROM_ALL)

add_commonlibsse_plugin(${PROJECT_NAME}
    NAME "Embers & Embraces"
    AUTHOR "thatskyrimh0e"
    USE_ADDRESS_LIBRARY
    SOURCES src/Figure.cpp src/Menu.cpp src/Pose.cpp src/Scene.cpp src/Texture.cpp src/plugin.cpp)

target_include_directories(${PROJECT_NAME} PRIVATE src)
target_include_directories(${PROJECT_NAME} SYSTEM PRIVATE extern)
target_compile_definitions(${PROJECT_NAME} PRIVATE NOMINMAX _CRT_SECURE_NO_WARNINGS)
target_compile_options(${PROJECT_NAME} PRIVATE /utf-8 /W3 /permissive- /Zc:preprocessor /bigobj)
target_link_libraries(${PROJECT_NAME} PRIVATE d3d11)
target_precompile_headers(${PROJECT_NAME} PRIVATE src/PCH.h)
# These never touch the game and include Windows or plain standard headers instead.
set_source_files_properties(src/Figure.cpp src/Pose.cpp src/Texture.cpp PROPERTIES SKIP_PRECOMPILE_HEADERS ON)
