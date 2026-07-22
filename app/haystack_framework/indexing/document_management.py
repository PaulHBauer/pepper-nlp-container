import json
import os.path
from datetime import datetime

import PyPDF2
from haystack.document_stores import FAISSDocumentStore
from haystack.nodes import DenseRetriever

from app import constants_db
from app.haystack_framework.exceptions.logic_exception import LogicException
from app.haystack_framework.indexing.indexing_pipeline import IndexingPipeline


class DocumentManagement:

    def __init__(self, document_store: FAISSDocumentStore):
        self._document_store = document_store
        self._indexing_pipeline = IndexingPipeline(document_store)
        self._document_name_set = self._initialize_name_set()
        self._document_name_information = self._initialize_information_dict()

    # add_documents = (document_name: str, file_path: str), delete_documents = (document_name: str)
    # raises exceptions when file_path is incorrect, document with given name already exists or the document not
    # from type .pdf is
    def update_stored_documents(self, add_documents: [(str, str)], delete_documents: [str],
                                retriever: DenseRetriever) -> str:
        changes: [str] = []
        # Validate all provided documents intended for addition
        for add_document_name, add_document_path in add_documents:
            self._check_new_document_format(add_document_name, add_document_path)
        # Delete documents
        for delete_document_name in delete_documents:
            if self._delete_document_with_name(delete_document_name):
                changes.append(f"deleted '{delete_document_name}'")
        # Add documents
        for (add_document_name, add_document_path) in add_documents:
            changes.append(self._add_new_document(add_document_name, add_document_path))
        if changes:
            self._document_store.update_embeddings(retriever)
            return "\n".join(changes).rstrip("\n")
        else:
            return "nothing deleted"

    def _check_new_document_format(self, name: str, file_path: str):
        if name in self._document_name_set:
            raise LogicException(f"document '{name}' can not be added, a document with same name already exists")
        if not os.path.exists(file_path):
            raise LogicException(
                f"file path of document '{name}' not found! Please check if the given path '{file_path}' is correct")
        if not file_path.endswith(".pdf"):
            raise LogicException(
                f"document has to be from type '.pdf' but is actually of type '{file_path.split('.')[-1]}'")

    def _add_new_document(self, name: str, file_path: str) -> str:
        store_size = self._document_store.get_document_count()
        self._indexing_pipeline.add_new_document(name, file_path)
        self._add_document_meta_information(name, file_path)
        # In case the document has overwritten an old one
        if store_size == self._document_store.get_document_count():
            overwritten_document = list(self._document_name_set - self._initialize_name_set())
            if overwritten_document:
                self._remove_document_meta_information(overwritten_document[0])
                return f"overwritten '{overwritten_document[0]}' with '{name}' (identical)"
        return f"added '{name}'"

    def _delete_document_with_name(self, name: str) -> bool:
        if name not in self._document_name_set:
            return False
        document_ids_to_delete = []
        for document in self._document_store.get_all_documents():
            if "name" in document.meta and document.meta["name"] == name:
                document_ids_to_delete.append(document.id)
        self._document_store.delete_documents(ids=document_ids_to_delete)
        self._remove_document_meta_information(name)
        return True

    def list_documents(self) -> [str]:
        """
        Lists all stored documents of the DocumentStore.

        :return: string array of all stored documents in format ['name (number pages, timestamp)', ...]
        """
        documents: [str] = []
        for name in self._list_document_names():
            documents.append(f"{name} ({self._document_name_information[name]})")
        return documents

    def _list_document_names(self) -> [str]:
        name_list = list(self._document_name_set)
        name_list.sort()
        return name_list

    def _initialize_name_set(self) -> set:
        name_set = set()
        for document in self._document_store.get_all_documents():
            name_set.add(document.meta["name"])
        return name_set

    def _initialize_information_dict(self) -> dict:
        created_dict: dict = self._create_information_dict()
        # Remove entries that are in the dictionary but not in the database
        for entry in (set(created_dict.keys()) - self._document_name_set):
            created_dict.pop(entry)
        # Add entries that are in the database but are missing in the dictionary
        for entry in (self._document_name_set - set(created_dict.keys())):
            created_dict[entry] = f"no information"
        return created_dict

    @staticmethod
    def _create_information_dict() -> dict:
        if os.path.exists(constants_db.FAISS_OWN_DICT_PATH):
            try:
                with open(constants_db.FAISS_OWN_DICT_PATH, "rb") as file:
                    return json.load(file)
            except json.decoder.JSONDecodeError:
                pass
        with open(constants_db.FAISS_OWN_DICT_PATH, "w"):
            return dict()

    def _add_document_meta_information(self, name: str, file_path: str):
        self._document_name_set.add(name)
        self._document_name_information[name] = f"{self._get_number_pages(file_path)} pages, {self._get_timestamp()}"
        self._store_dictionary()

    def _remove_document_meta_information(self, name: str):
        self._document_name_set.remove(name)
        self._document_name_information.pop(name)
        self._store_dictionary()

    def _store_dictionary(self):
        with open(constants_db.FAISS_OWN_DICT_PATH, "w") as file:
            json.dump(self._document_name_information, file)

    @staticmethod
    def _get_timestamp() -> str:
        return datetime.now().strftime("%d.%m.%Y T%H:%M")

    @staticmethod
    def _get_number_pages(file_path: str) -> int:
        with open(file_path, "rb") as file:
            return len(PyPDF2.PdfReader(file).pages)
