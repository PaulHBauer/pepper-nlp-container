from haystack.document_stores import BaseDocumentStore
from haystack.nodes import BaseRetriever
from haystack.pipelines import ExtractiveQAPipeline

from app.haystack_framework.querying.create_components import CreateComponents
from app.haystack_framework.querying.response import DetailedAnswer


class QueryManagement:

    def __init__(self, document_store: BaseDocumentStore):
        reader = CreateComponents.create_farm_reader()
        retriever = CreateComponents.create_embedding_retriever(document_store=document_store)
        self.pipeline = ExtractiveQAPipeline(reader, retriever)
        self.prompt_node = CreateComponents.create_prompt_node()

    def run_simple_query(self, query: str, retriever_top_k: int) -> str:
        answer = self._raw_query(query, retriever_top_k)["answers"][0].answer
        return self.prompt_node(query=query, answer=answer)[0]

    def run_complex_query(self, query: str, retriever_top_k: int) -> DetailedAnswer:
        answer = self._raw_query(query, retriever_top_k)
        answer_sentence = self.prompt_node(query=query, answer=answer["answers"][0].answer)[0]
        return DetailedAnswer(query, answer, answer_sentence)

    # Pass retriever model, type information are needed for function document_store.update_embeddings(retriever).
    def get_retriever(self):
        return self.pipeline.get_nodes_by_class(BaseRetriever)

    def _raw_query(self, query: str, retriever_top_k=8, reader_top_k=1):
        return self.pipeline.run(query=query,
                                 params={"Retriever": {"top_k": retriever_top_k}, "Reader": {"top_k": reader_top_k}})
