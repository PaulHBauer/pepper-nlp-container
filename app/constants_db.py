import os.path
import sys
import os
from app.haystack_framework.database.database_config import DatabaseConfig

# Database constants file
# - "External database" refers to a distinct database server, as exemplified in the
#   base-container image.
# - "Internal database" pertains to a local database containing a .db file, primarily employed
#   for testing purposes prior to deployment.

#
# Settings editable by the user
#
_EXTERNAL_DB_CONFIG = {
    'user': os.getenv('MYSQL_USER'),
    'password': os.getenv('MYSQL_PASSWORD'),
    'host': os.getenv('MYSQL_HOST'),
    'port': '3306',
    'database': os.getenv('MYSQL_DATABASE')
}
DATABASE_CONFIG = DatabaseConfig.DEPENDING_ON_OS  # TODO: adjust for your own usage!

#
# These variables will be set automatically
#

# Data directory
_DATA_DIRECTORY = os.path.dirname(os.path.abspath(__file__)) + "/data_mounted/"

# Upload directory
UPLOAD_DIRECTORY = _DATA_DIRECTORY + "uploads/"

# FAISS files
_FAISS_DIRECTORY = _DATA_DIRECTORY + "faiss/"
FAISS_INDEX_PATH = _FAISS_DIRECTORY + "index.faiss"
FAISS_CONFIG_PATH = _FAISS_DIRECTORY + "config.json"
FAISS_OWN_DICT_PATH = _FAISS_DIRECTORY + "stored_dictionary.json"

# External database configuration
_EXTERNAL_DB_PATH = (
    f"mysql+pymysql://{_EXTERNAL_DB_CONFIG['user']}:{_EXTERNAL_DB_CONFIG['password']}@{_EXTERNAL_DB_CONFIG['host']}:"
    f"{_EXTERNAL_DB_CONFIG['port']}/{_EXTERNAL_DB_CONFIG['database']}")
DATABASE_BACKUP_FILE = _DATA_DIRECTORY + "db_backup/backup.sql"
EXT_DB_NAME = _EXTERNAL_DB_CONFIG['database']
EXT_DB_USER = _EXTERNAL_DB_CONFIG['user']
EXT_DB_PASSWORD = _EXTERNAL_DB_CONFIG['password']

# Internal database configuration
_Internal_DB_PATH = "sqlite:///" + _FAISS_DIRECTORY + "faiss_document_store.db"

# Which database is in use, final database path
if DATABASE_CONFIG == DatabaseConfig.EXTERNAL:
    DATABASE_PATH = _EXTERNAL_DB_PATH
elif DATABASE_CONFIG == DatabaseConfig.INTERNAL:
    DATABASE_PATH = _Internal_DB_PATH
else:
    DATABASE_PATH = _Internal_DB_PATH if sys.platform in {"darwin", "win32", "win64"} else _EXTERNAL_DB_PATH

EXTERNAL_DB_BOOL = (DATABASE_PATH == _EXTERNAL_DB_PATH)
