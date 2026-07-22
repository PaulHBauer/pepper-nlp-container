from haystack import Pipeline
from haystack.document_stores import BaseDocumentStore
from haystack.nodes import PreProcessor

from app.haystack_framework.indexing.adjusted_pdf_converter import AdjustedPdfConverter

SPLIT_LENGTH = 250  # standard is 200
SPLIT_OVERLAP = 0  # standard is 0


class IndexingPipeline:

    def __init__(self, document_store: BaseDocumentStore):
        self._document_store = document_store
        self._converter = AdjustedPdfConverter()
        self._pipeline = self._build_indexing_pipeline()

    def add_new_document(self, name: str, file_path: str):
        self._converter.set_document_name(name)
        self._pipeline.run_batch(file_paths=[file_path])

    def _build_indexing_pipeline(self) -> Pipeline:
        indexing_pipeline = Pipeline()
        indexing_pipeline.add_node(component=self._converter, name="Converter", inputs=["File"])
        indexing_pipeline.add_node(component=self._define_preprocessor(), name="PreProcessor", inputs=["Converter"])
        indexing_pipeline.add_node(component=self._document_store, name="DocumentStore", inputs=["PreProcessor"])
        return indexing_pipeline

    @staticmethod
    def _define_preprocessor() -> PreProcessor:
        return PreProcessor(
            clean_whitespace=True,
            clean_header_footer=True,
            clean_empty_lines=True,
            split_by="word",
            split_length=SPLIT_LENGTH,
            split_overlap=SPLIT_OVERLAP,
            split_respect_sentence_boundary=True,
        )
