# SPDX-License-Identifier: MIT
# Webscape Netfarer, Qt 6 build (the .pro file is the Qt 5 build)
cmake_minimum_required(VERSION 3.22)
project(Netfarer LANGUAGES CXX)
set(CMAKE_AUTOMOC ON)
set(CMAKE_AUTORCC ON)
find_package(Qt6 REQUIRED COMPONENTS Widgets Network)
qt_add_executable(Netfarer main.cpp netfarer.qrc)
target_link_libraries(Netfarer PRIVATE Qt6::Widgets Qt6::Network)
