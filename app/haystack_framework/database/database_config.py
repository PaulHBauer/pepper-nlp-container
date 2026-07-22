from enum import Enum, auto


# This enum defines various database configurations that determine how application data is stored. Each enum member
#  corresponds to a specific configuration, with different behaviors and requirements.

# Options:
# - INTERNAL: Use this option when you want to use an internal database with a .db file. All settings are
#   configured automatically
# - EXTERNAL: Choose this option to use an external database. In this case, the user is
#   responsible for specifying the database access data.
# - DEPENDING_ON_OS: This option automatically selects between internal and external databases based on the operating
#   system. It connects to an automatic database on Linux and uses an internal managed database on Windows or macOS.
class DatabaseConfig(Enum):
    INTERNAL = auto()
    EXTERNAL = auto()
    DEPENDING_ON_OS = auto()
