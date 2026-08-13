#ifndef EEO_RECOVERY_H
#define EEO_RECOVERY_H

#include <string>
#include <vector>

namespace eeo {

struct RecoveryAction {
  enum Type {
    DELETE_FILE,
    DELETE_DIRECTORY,
    EXECUTE_COMMAND,
    RESTORE_WALLPAPER,
    RESTORE_HOMEPAGE,
    KILL_PROCESS,
    UNINSTALL_SOFTWARE,
  };
  Type type;
  std::string target;
  std::string value;
};

class Recovery {
 public:
  Recovery();

  void add_action(const RecoveryAction& action);
  void execute_all();
  void clear();

  static Recovery default_session_cleanup();

 private:
  void execute_single(const RecoveryAction& action);

  std::vector<RecoveryAction> actions_;
};

}  // namespace eeo

#endif /* EEO_RECOVERY_H */
