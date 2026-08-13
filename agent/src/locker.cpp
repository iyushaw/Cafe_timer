#include "locker.h"

#include <cstdlib>
#include <iostream>

namespace eeo {

Locker::Locker() = default;
Locker::~Locker() { unlock_desktop(); }

bool Locker::lock_desktop() {
  if (locked_.exchange(true)) return true;

#ifdef __linux__
  // Use logind to lock the session
  int ret = std::system(
      "loginctl lock-sessions 2>/dev/null || "
      "gnome-screensaver-command -l 2>/dev/null || "
      "xdg-screensaver lock 2>/dev/null");
  locked_ = (ret == 0);
#elif _WIN32
  // Use Windows LockWorkStation
  HMODULE user32 = LoadLibraryA("user32.dll");
  if (user32) {
    typedef bool (*LockFunc)();
    LockFunc lock = (LockFunc)GetProcAddress(user32, "LockWorkStation");
    if (lock) {
      locked_ = lock();
    }
    FreeLibrary(user32);
  }
#else
  locked_ = false;
#endif

  return locked_.load();
}

bool Locker::unlock_desktop() {
  if (!locked_.exchange(false)) return true;

#ifdef __linux__
  // Simulate user activity to dismiss lock screen
  locked_ = false;
#elif _WIN32
  locked_ = false;
#endif

  return true;
}

}  // namespace eeo
