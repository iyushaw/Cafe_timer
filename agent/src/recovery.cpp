#include "recovery.h"

#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>

namespace fs = std::filesystem;

namespace eeo {

Recovery::Recovery() = default;

void Recovery::add_action(const RecoveryAction& action) {
  actions_.push_back(action);
}

void Recovery::execute_all() {
  for (const auto& action : actions_) {
    execute_single(action);
  }
  actions_.clear();
}

void Recovery::clear() { actions_.clear(); }

void Recovery::execute_single(const RecoveryAction& action) {
  try {
    switch (action.type) {
      case RecoveryAction::DELETE_FILE:
        if (fs::exists(action.target)) {
          fs::remove(action.target);
        }
        break;

      case RecoveryAction::DELETE_DIRECTORY:
        if (fs::exists(action.target)) {
          fs::remove_all(action.target);
        }
        break;

      case RecoveryAction::EXECUTE_COMMAND:
        std::system(action.target.c_str());
        break;

      case RecoveryAction::RESTORE_WALLPAPER:
#ifdef __linux__
        {
          std::string cmd = "gsettings set org.gnome.desktop.background "
                            "picture-uri 'file://" +
                            action.target + "'";
          std::system(cmd.c_str());
        }
#elif _WIN32
        {
          std::string cmd =
              "reg add \"HKCU\\Control Panel\\Desktop\" "
              "/v Wallpaper /t REG_SZ /d \"" +
              action.target + "\" /f";
          std::system(cmd.c_str());
        }
#endif
        break;

      case RecoveryAction::RESTORE_HOMEPAGE:
        // Reset browser homepages to default
        break;

      case RecoveryAction::KILL_PROCESS:
#ifdef __linux__
        {
          std::string cmd = "pkill -f " + action.target;
          std::system(cmd.c_str());
        }
#elif _WIN32
        {
          std::string cmd = "taskkill /F /IM " + action.target;
          std::system(cmd.c_str());
        }
#endif
        break;

      case RecoveryAction::UNINSTALL_SOFTWARE:
        break;
    }
  } catch (const std::exception& e) {
    std::cerr << "[Recovery] Error executing action: " << e.what()
              << std::endl;
  }
}

Recovery Recovery::default_session_cleanup() {
  Recovery r;

  // Remove user temp files
  r.add_action({RecoveryAction::DELETE_DIRECTORY,
                "/tmp/eeo-session-tmp", ""});

  // Restore default wallpaper
  r.add_action({RecoveryAction::RESTORE_WALLPAPER,
                "/usr/share/backgrounds/default.png", ""});

  // Kill unwanted user processes
  r.add_action({RecoveryAction::KILL_PROCESS, "steam", ""});
  r.add_action({RecoveryAction::KILL_PROCESS, "discord", ""});

  return r;
}

}  // namespace eeo
