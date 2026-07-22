from typing import Optional

from app import constants_db
from app.haystack_framework.database.database_management import DatabaseManagement
from app.haystack_framework.exceptions.logic_exception import LogicException
from app.haystack_framework.indexing.document_management import DocumentManagement
from app.haystack_framework.querying.response import Response, DetailedError
from app.haystack_framework.querying.query_management import QueryManagement


class HaystackInterface:
    def __init__(self):
        self._document_store = DatabaseManagement().create_document_store()
        self._document_management = DocumentManagement(self._document_store)
        self._query_management = QueryManagement(self._document_store)
        self._working_on_document_store = False

    # DocumentManagement
    def modify_document_store(self, add_documents: [(str, str)] = None, delete_documents: [str] = None) -> str:
        add_documents = add_documents if add_documents is not None else []
        delete_documents = delete_documents if delete_documents is not None else []
        self._working_on_document_store = True
        try:
            modify_log: str = self._document_management.update_stored_documents(add_documents, delete_documents,
                                                                                self._query_management.get_retriever()[
                                                                                    0])
            self._document_store.save(index_path=constants_db.FAISS_INDEX_PATH,
                                      config_path=constants_db.FAISS_CONFIG_PATH)
            self._working_on_document_store = False
            DatabaseManagement.backup_database()
            return modify_log
        except LogicException as logic_exception:
            self._working_on_document_store = False
            return f"Error: {logic_exception}"

    def list_documents(self):
        return self._document_management.list_documents()

    # Returns the query result as a string. In the event of an error, it provides the error message as
    # a plain string in the format "Error, [message]".
    def simple_query(self, query: str, retriever_top_k: int = 8) -> str:
        if self._query_check() is not None:
            return self._query_check()
        return self._query_management.run_simple_query(query, retriever_top_k)

    # Returns a DetailedAnswer object in case of success, while in case of an error,
    # a DetailedError object will be returned.
    def complex_query(self, query: str, retriever_top_k: int = 8) -> Response:
        if self._query_check() is not None:
            return DetailedError(self._query_check())
        return self._query_management.run_complex_query(query, retriever_top_k)

    def _query_check(self) -> Optional[str]:
        if self._working_on_document_store:
            return ("The document store is currently being updated, please wait briefly and then try submitting a new "
                    "request.")
        if not self.list_documents():
            return "No documents added to the document store!"
        return None
