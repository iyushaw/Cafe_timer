cmake_minimum_required(VERSION 3.20)
project(eeo-agent CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(Protobuf REQUIRED)
find_package(gRPC REQUIRED)
find_package(OpenSSL REQUIRED)
find_package(CURL REQUIRED)

add_executable(eeo-agent
  src/main.cpp
  src/watchdog.cpp
  src/grpc_client.cpp
  src/recovery.cpp
  src/locker.cpp
)

target_include_directories(eeo-agent PRIVATE include)
target_link_libraries(eeo-agent
  protobuf::libprotobuf
  gRPC::grpc++
  OpenSSL::SSL
  OpenSSL::Crypto
  CURL::libcurl
)
