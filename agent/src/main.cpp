#include <atomic>
#include <chrono>
#include <csignal>
#include <iostream>
#include <thread>

#include "embedded_config.h"
#include "grpc_client.h"
#include "locker.h"
#include "recovery.h"
#include "watchdog.h"

static std::atomic<bool> g_running{true};

void signal_handler(int) { g_running = false; }

int main() {
  std::signal(SIGINT, signal_handler);
  std::signal(SIGTERM, signal_handler);

  std::cout << "[EEO Agent] Starting v0.1.0"
            << "\n  Agent ID: " << EEO_AGENT_ID
            << "\n  Org:      " << EEO_ORGANIZATION
            << "\n  Server:   " << EEO_SERVER_URL << std::endl;

  eeo::Watchdog watchdog(10);
  watchdog.start();

  eeo::GrpcClient client(EEO_SERVER_URL, EEO_AGENT_ID);
  eeo::Locker locker;
  eeo::Recovery recovery = eeo::Recovery::default_session_cleanup();

  client.on_command([&](const eeo::CommandData& cmd) {
    switch (cmd.action) {
      case 0:  // LOCK
        locker.lock_desktop();
        break;
      case 1:  // UNLOCK
        locker.unlock_desktop();
        break;
      case 2:  // REBOOT
#ifdef __linux__
        std::system("reboot");
#elif _WIN32
        std::system("shutdown /r /t 5");
#endif
        break;
      case 3:  // SHUTDOWN
#ifdef __linux__
        std::system("poweroff");
#elif _WIN32
        std::system("shutdown /s /t 5");
#endif
        break;
      case 4:  // EXECUTE_SCRIPT
        if (!cmd.payload.empty()) {
          std::system(cmd.payload.c_str());
        }
        break;
      case 5:  // UPDATE
        std::cout << "[EEO Agent] Update requested (not yet implemented)"
                  << std::endl;
        break;
    }
  });

  if (client.connect()) {
    std::cout << "[EEO Agent] Connected to server" << std::endl;

    while (g_running.load() && client.is_connected()) {
      eeo::HeartbeatData hb;
      hb.agent_id = EEO_AGENT_ID;
      hb.hostname = EEO_AGENT_ID;
      hb.cpu_percent = 0.0;
      hb.ram_percent = 0.0;
      hb.active_user = "unknown";
      client.send_heartbeat(hb);
      std::this_thread::sleep_for(std::chrono::seconds(5));
    }
  } else {
    std::cerr << "[EEO Agent] Failed to connect to server" << std::endl;
  }

  // Session ended — run recovery
  std::cout << "[EEO Agent] Running session recovery..." << std::endl;
  recovery.execute_all();

  client.disconnect();
  watchdog.stop();

  std::cout << "[EEO Agent] Shutdown complete" << std::endl;
  return 0;
}
