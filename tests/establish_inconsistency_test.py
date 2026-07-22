from haystack import Pipeline
from haystack.document_stores import FAISSDocumentStore
from haystack.nodes import PreProcessor

from app.haystack_framework.indexing.adjusted_pdf_converter import AdjustedPdfConverter

# Test class for adding documents to a document store without indexing them in the ".faiss" file.
# Important: after test execution the database and the faiss file are not consistent anymore!
# Document store is defined by the following paths:
FAISS_DIRECTORY = "./data/faiss/"
INDEX_FILE = "index.faiss"
CONFIG_FILE = "config.json"


def add_documents_without_indexing_them(document_store, document_name, document_path):
    converter = AdjustedPdfConverter()
    converter.set_document_name(document_name)
    indexing_pipeline = Pipeline()
    indexing_pipeline.add_node(component=converter, name="Converter", inputs=["File"])
    indexing_pipeline.add_node(
        component=PreProcessor(clean_whitespace=True, clean_header_footer=True, clean_empty_lines=True, split_by="word",
                               split_length=250, split_respect_sentence_boundary=True),
        name="PreProcessor",
        inputs=["Converter"])
    indexing_pipeline.add_node(component=document_store, name="DocumentStore", inputs=["PreProcessor"])
    indexing_pipeline.run_batch(file_paths=[document_path])
    document_store.save(index_path=f"{FAISS_DIRECTORY}{INDEX_FILE}", config_path=f"{FAISS_DIRECTORY}{CONFIG_FILE}")


def create_document_store():
    return FAISSDocumentStore.load(index_path=f"{FAISS_DIRECTORY}{INDEX_FILE}",
                                   config_path=f"{FAISS_DIRECTORY}{CONFIG_FILE}")


def add_test_main():
    doc_name = "modellingpart"
    doc_path = "./data/pdf/modelling-module-part.pdf"
    add_documents_without_indexing_them(document_store=create_document_store(), document_name=doc_name,
                                        document_path=doc_path)


if __name__ == "__main__":
    add_test_main()
