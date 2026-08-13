#include "grpc_client.h"
#include "embedded_config.h"

#include <algorithm>
#include <cstring>
#include <iostream>

#ifdef _WIN32
#include <winsock2.h>
#include <ws2tcpip.h>
#else
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <netdb.h>
#include <unistd.h>
#endif

namespace eeo {

GrpcClient::GrpcClient(const std::string& server_url,
                       const std::string& agent_id)
    : server_url_(server_url), agent_id_(agent_id) {}

GrpcClient::~GrpcClient() { disconnect(); }

bool GrpcClient::connect() {
  // Parse server URL (host:port)
  auto colon_pos = server_url_.find(':');
  if (colon_pos == std::string::npos) return false;

  std::string host = server_url_.substr(0, colon_pos);
  int port = std::stoi(server_url_.substr(colon_pos + 1));

#ifdef _WIN32
  WSADATA wsa_data;
  if (WSAStartup(MAKEWORD(2, 2), &wsa_data) != 0) return false;
#endif

  sock_fd_ = static_cast<int>(::socket(AF_INET, SOCK_STREAM, 0));
  if (sock_fd_ < 0) return false;

  struct hostent* server = gethostbyname(host.c_str());
  if (!server) {
    ::close(sock_fd_);
    sock_fd_ = -1;
    return false;
  }

  struct sockaddr_in addr;
  std::memset(&addr, 0, sizeof(addr));
  addr.sin_family = AF_INET;
  std::memcpy(&addr.sin_addr.s_addr, server->h_addr, server->h_length);
  addr.sin_port = htons(port);

  if (::connect(sock_fd_, (struct sockaddr*)&addr, sizeof(addr)) < 0) {
    ::close(sock_fd_);
    sock_fd_ = -1;
    return false;
  }

  connected_ = true;
  recv_thread_ = std::thread(&GrpcClient::receive_loop, this);
  return true;
}

void GrpcClient::disconnect() {
  stop_requested_ = true;
  connected_ = false;
  if (sock_fd_ >= 0) {
    ::close(sock_fd_);
    sock_fd_ = -1;
  }
  if (recv_thread_.joinable()) recv_thread_.join();
}

void GrpcClient::send_heartbeat(const HeartbeatData& hb) {
  if (!connected_.load()) return;

  std::string msg =
      R"({"type":"heartbeat","agent_id":")" + hb.agent_id +
      R"(","hostname":")" + hb.hostname +
      R"(","cpu_percent":)" + std::to_string(hb.cpu_percent) +
      R"(,"ram_percent":)" + std::to_string(hb.ram_percent) +
      R"(,"active_user":")" + hb.active_user +
      R"(","uptime_seconds":)" + std::to_string(hb.uptime_seconds) +
      "}";

  uint32_t len = htonl(static_cast<uint32_t>(msg.size()));
  ::send(sock_fd_, reinterpret_cast<const char*>(&len), 4, 0);
  ::send(sock_fd_, msg.data(), msg.size(), 0);
}

void GrpcClient::on_command(CommandCallback cb) {
  command_callback_ = std::move(cb);
}

void GrpcClient::receive_loop() {
  while (!stop_requested_.load() && connected_.load()) {
    uint32_t net_len;
    int n = ::recv(sock_fd_, reinterpret_cast<char*>(&net_len), 4, MSG_WAITALL);
    if (n <= 0) {
      connected_ = false;
      break;
    }

    uint32_t len = ntohl(net_len);
    std::string buf(len, '\0');
    n = ::recv(sock_fd_, buf.data(), len, MSG_WAITALL);
    if (n <= 0) {
      connected_ = false;
      break;
    }

    if (command_callback_) {
      CommandData cmd;
      cmd.command_id = "parsed";
      cmd.action = 0;
      command_callback_(cmd);
    }
  }
}

}  // namespace eeo
