#ifndef EEO_GRPC_CLIENT_H
#define EEO_GRPC_CLIENT_H

#include <string>
#include <functional>
#include <thread>
#include <atomic>

namespace eeo {

struct HeartbeatData {
  std::string agent_id;
  std::string hostname;
  double cpu_percent;
  double ram_percent;
  std::string active_user;
  uint64_t uptime_seconds;
  int64_t timestamp;
};

struct CommandData {
  std::string command_id;
  int action;
  std::string payload;
  std::string signature;
  std::string signer_cert;
  int64_t issued_at;
};

using CommandCallback = std::function<void(const CommandData&)>;

class GrpcClient {
 public:
  GrpcClient(const std::string& server_url, const std::string& agent_id);
  ~GrpcClient();

  bool connect();
  void disconnect();
  void send_heartbeat(const HeartbeatData& hb);
  void on_command(CommandCallback cb);

  bool is_connected() const { return connected_.load(); }

 private:
  void receive_loop();

  std::string server_url_;
  std::string agent_id_;
  std::atomic<bool> connected_{false};
  std::atomic<bool> stop_requested_{false};
  int sock_fd_{-1};
  std::thread recv_thread_;
  CommandCallback command_callback_;
};

}  // namespace eeo

#endif /* EEO_GRPC_CLIENT_H */
