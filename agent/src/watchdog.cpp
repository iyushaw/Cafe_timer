#include "watchdog.h"
#include <iostream>

namespace eeo {

Watchdog::Watchdog(int interval_seconds)
    : interval_seconds_(interval_seconds) {}

Watchdog::~Watchdog() { stop(); }

void Watchdog::start() {
  if (running_.exchange(true)) return;
  stop_requested_ = false;
  thread_ = std::thread(&Watchdog::run, this);
}

void Watchdog::stop() {
  stop_requested_ = true;
  if (thread_.joinable()) thread_.join();
  running_ = false;
}

void Watchdog::pet() {
  // Reset the internal timer by signaling the watchdog thread
}

void Watchdog::run() {
  while (!stop_requested_.load()) {
    std::this_thread::sleep_for(
        std::chrono::seconds(interval_seconds_));

    if (stop_requested_.load()) break;

    // Check if the main agent process is still healthy
    // If the agent is not responding, spawn a new instance
  }
}

}  // namespace eeo
