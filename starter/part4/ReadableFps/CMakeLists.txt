cmake_minimum_required(VERSION 3.22)
project(ReadableFps LANGUAGES CXX)

find_package(Qt6 REQUIRED COMPONENTS Quick)
find_package(gz-gui 10 REQUIRED)
find_package(gz-plugin 4 REQUIRED COMPONENTS register)

add_library(ReadableFps SHARED ReadableFps.cc)
target_compile_features(ReadableFps PRIVATE cxx_std_17)
target_link_libraries(ReadableFps PRIVATE gz-gui::gz-gui gz-plugin::register Qt6::Quick)
qt_add_resources(ReadableFps ui PREFIX "/ReadableFps" FILES ReadableFps.qml)
install(TARGETS ReadableFps LIBRARY DESTINATION plugins)
