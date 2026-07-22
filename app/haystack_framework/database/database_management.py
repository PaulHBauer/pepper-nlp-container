import os
from pathlib import Path

from haystack.document_stores import FAISSDocumentStore
from sqlalchemy import create_engine, MetaData
from sqlalchemy.exc import SQLAlchemyError

import sqlite3

from app import constants_db
from app.haystack_framework.input_output import IOManagement


class DatabaseManagement:
    _ERROR_INCONSISTENCY = 0
    _ERROR_INTERNAL_DB_NOT_VALID = 1
    _ERROR_EXTERNAL_DB_NOT_VALID = 2

    def create_document_store(self) -> FAISSDocumentStore:
        if constants_db.EXTERNAL_DB_BOOL:
            return self._create_document_store_external_database()
        else:
            return self._create_document_store_internal_database()

    # External database (DEPLOYMENT)
    def _create_document_store_external_database(self) -> FAISSDocumentStore:
        valid_database = self._validate_external_database()
        valid_faiss = self._validate_faiss_files()
        if valid_database and valid_faiss:
            try:
                return FAISSDocumentStore.load(index_path=constants_db.FAISS_INDEX_PATH,
                                               config_path=constants_db.FAISS_CONFIG_PATH)
            except ValueError:
                return self._repair_database(external_db=True, error_code=self._ERROR_INCONSISTENCY)
        elif valid_database and not valid_faiss:
            return FAISSDocumentStore(sql_url=constants_db.DATABASE_PATH)  # progress_bar=False
        else:
            return self._repair_database(external_db=True, error_code=self._ERROR_EXTERNAL_DB_NOT_VALID)

    @staticmethod
    def _validate_external_database(url: str = constants_db.DATABASE_PATH) -> bool:
        try:
            engine = create_engine(url)
            engine.execute(f"ALTER DATABASE `{constants_db.EXT_DB_NAME}` CHARACTER SET utf8")
            engine.dispose()
            return True
        except SQLAlchemyError:
            return False

    @staticmethod
    def _reset_external_database(url: str = constants_db.DATABASE_PATH):
        try:
            engine = create_engine(url)
            meta_data = MetaData()
            meta_data.reflect(bind=engine)
            with engine.connect() as connection:
                for table in reversed(meta_data.sorted_tables):
                    if table.name in ["document", "label", "meta_document", "meta_label"]:
                        connection.execute(table.delete())
            return True
        except SQLAlchemyError:
            return False

    # Internal database (NON-DEPLOYMENT)
    def _create_document_store_internal_database(self) -> FAISSDocumentStore:
        if self._validate_internal_sql_database() and self._validate_faiss_files():
            # Load FAISSDocumentStore when all files exist and are valid. A ValueError can be thrown due inconsistency.
            try:
                return FAISSDocumentStore.load(index_path=constants_db.FAISS_INDEX_PATH,
                                               config_path=constants_db.FAISS_CONFIG_PATH)
            except ValueError:
                return self._repair_database(external_db=False, error_code=self._ERROR_INCONSISTENCY)
        elif not self._validate_faiss_files():
            # Create new FAISSDocumentStore when faiss files are missing.
            # In case no .db file exists a new one will be created.
            try:
                return FAISSDocumentStore(sql_url=constants_db.DATABASE_PATH)  # progress_bar=False
            except ValueError:
                return self._repair_database(external_db=False, error_code=self._ERROR_INCONSISTENCY)
        else:
            # Case when faiss files exists but .db file is not valid.
            return self._repair_database(external_db=False, error_code=self._ERROR_INTERNAL_DB_NOT_VALID)

    # should work for SQLite databases
    @staticmethod
    def _validate_internal_sql_database(file_path: str = constants_db.DATABASE_PATH) -> bool:
        if not file_path.endswith(".db"):
            return False
        if not Path(file_path.replace("sqlite:///", "")).exists():
            return False
        try:
            with sqlite3.connect(file_path.replace("sqlite:///", "")) as connection:
                # noinspection SqlNoDataSourceInspection,SqlDialectInspection
                connection.cursor().execute("SELECT name FROM sqlite_master WHERE type='table' LIMIT 1")
                return True
        except sqlite3.Error:
            return False

    @staticmethod
    def _reset_internal_database(database_path: str = constants_db.DATABASE_PATH):
        if Path(database_path.replace("sqlite:///", "")).exists():
            os.remove(Path(database_path.replace("sqlite:///", "")))

    # Shared methods
    def _repair_database(self, external_db: bool, error_code: int) -> FAISSDocumentStore:
        if error_code == self._ERROR_EXTERNAL_DB_NOT_VALID:
            IOManagement.print_out(f"Error, a connection to the database '{constants_db.DATABASE_PATH}' could not be "
                                   f"established.\nPlease check the setting '_EXTERNAL_DB_PATH' in 'constants_db.py'. "
                                   f"The program will be terminated.")
        else:
            message = ["an inconsistency between the database and FAISS embedding exist",
                       f"the database under '{constants_db.DATABASE_PATH}' can not be validated"]
            IOManagement.print_out(f"Error: {message[error_code]}. The program cannot commence without resolving this "
                                   f"issue.\nType [Y]es to initiate the program with an empty database (existing "
                                   f"files will be removed), or [N]o to terminate the program.")
            if IOManagement.read_input().lower() in {"y", "yes"}:
                self._repair_reset(external_db)
                return FAISSDocumentStore(sql_url=constants_db.DATABASE_PATH)
        exit()

    def _repair_reset(self, external_db: bool):
        self._delete_faiss_files()
        if external_db:
            self._reset_external_database()
        else:
            self._reset_internal_database()

    @staticmethod
    def _validate_faiss_files(index_path: str = constants_db.FAISS_INDEX_PATH,
                              config_path: str = constants_db.FAISS_CONFIG_PATH) -> bool:
        return Path(index_path).exists() and Path(config_path).exists()

    @staticmethod
    def _delete_faiss_files(index_path: str = constants_db.FAISS_INDEX_PATH,
                            config_path: str = constants_db.FAISS_CONFIG_PATH,
                            dict_path: str = constants_db.FAISS_OWN_DICT_PATH):
        if Path(index_path).exists():
            os.remove(Path(index_path))
        if Path(config_path).exists():
            os.remove(Path(config_path))
        if Path(dict_path).exists():
            os.remove(Path(dict_path))

    # Store and load of an external MySQL database
    @staticmethod
    def restore_database(url: str = constants_db.DATABASE_PATH, backup_file: str = constants_db.DATABASE_BACKUP_FILE):
        return

        # Shell
        # if constants_db.EXTERNAL_DB_BOOL and Path(backup_file).exists():
        #     command = (f"mysql -u {constants_db.EXT_DB_USER} -p{constants_db.EXT_DB_PASSWORD}"
        #                f" {constants_db.EXT_DB_NAME} < {backup_file}")
        #     subprocess.run(command, shell=True, check=True)

        # Python
        # try:
        #     engine = create_engine(url)
        #     session = sessionmaker(bind=engine)
        #
        #     with session() as new_session:
        #         metadata = MetaData(bind=engine)
        #         metadata.reflect()
        #         with open(backup_file, 'r') as f:
        #             statements = f.read().split(';')
        #         for statement in statements:
        #             if statement.strip():
        #                 new_session.execute(statement)
        #         new_session.commit()
        # except SQLAlchemyError as e:
        #     InputOutputManagement.print_out("Error while trying to restore the database.")

    @staticmethod
    def backup_database(url: str = constants_db.DATABASE_PATH, backup_file: str = constants_db.DATABASE_BACKUP_FILE):
        return

        # Shell
        # if constants_db.EXTERNAL_DB_BOOL and Path(backup_file).exists():
        #     command = (f"mysqldump -u {constants_db.EXT_DB_USER} -p{constants_db.EXT_DB_PASSWORD}"
        #                f" {constants_db.EXT_DB_NAME} > {backup_file}")
        #     subprocess.run(command, shell=True, check=True)

        # Python
        # try:
        #     engine = create_engine(url)
        #     session = sessionmaker(bind=engine)
        #     with session() as new_session:
        #         metadata = MetaData(bind=engine)
        #         metadata.reflect()
        #         os.makedirs(os.path.dirname(backup_file), exist_ok=True)
        #         with open(backup_file, 'w') as f:
        #             for table in metadata.sorted_tables:
        #                 rows = new_session.query(table).all()
        #                 for row in rows:
        #                     row_data = ', '.join([f"'{str(getattr(row, col.name))}'" for col in table.columns])
        #                     # noinspection SqlDialectInspection,SqlNoDataSourceInspection
        #                     f.write(f"INSERT INTO {table.name} VALUES ({row_data});\n")
        # except SQLAlchemyError as e:
        #     InputOutputManagement.print_out("Error while loading backing up the database.")
