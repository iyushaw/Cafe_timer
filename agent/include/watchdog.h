#ifndef EEO_WATCHDOG_H
#define EEO_WATCHDOG_H

#include <chrono>
#include <thread>
#include <atomic>

namespace eeo {

class Watchdog {
 public:
  Watchdog(int interval_seconds = 5);
  ~Watchdog();

  void start();
  void stop();
  void pet();

  bool is_running() const { return running_.load(); }

 private:
  void run();

  std::atomic<bool> running_{false};
  std::atomic<bool> stop_requested_{false};
  std::thread thread_;
  int interval_seconds_;
};

}  // namespace eeo

#endif /* EEO_WATCHDOG_H */
