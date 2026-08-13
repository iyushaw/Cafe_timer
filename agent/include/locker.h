#ifndef EEO_LOCKER_H
#define EEO_LOCKER_H

#include <atomic>

namespace eeo {

class Locker {
 public:
  Locker();
  ~Locker();

  bool lock_desktop();
  bool unlock_desktop();
  bool is_locked() const { return locked_.load(); }

 private:
  std::atomic<bool> locked_{false};

#ifdef _WIN32
  void* hook_handle_{nullptr};
#elif defined(__linux__)
  // Linux: uses logind/screenlocker D-Bus calls
#endif
};

}  // namespace eeo

#endif /* EEO_LOCKER_H */
