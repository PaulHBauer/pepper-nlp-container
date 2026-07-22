from haystack.nodes import DenseRetriever, EmbeddingRetriever, MultihopEmbeddingRetriever, FARMReader, PromptNode, \
    PromptModel
from haystack.nodes.prompt.invocation_layer import HFLocalInvocationLayer

from app import constants_system


class CreateComponents:

    # Create a Retriever Component
    # This method creates and returns a DenseRetriever object, which is a superclass of EmbeddingRetriever.
    # - `document_store` represents the underlying document store from which the retriever should retrieve documents.
    # - `retriever_model` specifies the model to be used; by default it is set using a constant from `constants_system`.
    # - `multihop` determines whether a multihop retriever should be used or not.
    @staticmethod
    def create_embedding_retriever(document_store, retriever_model=constants_system.RETRIEVER_MODEL,
                                   multihop=constants_system.RETRIEVER_MULTIHOP_BOOL) -> DenseRetriever:
        if not multihop:
            return EmbeddingRetriever(document_store=document_store, embedding_model=retriever_model.value)
        else:
            return MultihopEmbeddingRetriever(document_store=document_store, embedding_model=retriever_model.value,
                                              model_format="sentence_transformers")

    # Create a Reader component
    # This method creates and returns a FarmReader object.
    # - `model` specifies the model to be used; by default it is set using a constant from `constants_system`.
    @staticmethod
    def create_farm_reader(model=constants_system.READER_MODEL) -> FARMReader:
        return FARMReader(model_name_or_path=model.value, use_gpu=True)

    # Create a PromptNode component
    # This method created and returns a PromptNode object.
    # - `model` specifies the model and...
    # - `template` the template to be used; by default both parameters are set using a constant from `constants_system`.
    @staticmethod
    def create_prompt_node(model=constants_system.PROMPT_NODE_MODEL,
                           template=constants_system.PROMPT_NODE_TEMPLATE) -> PromptNode:
        # The PromptModel creation is needed, otherwise following error will occur:
        # https://github.com/deepset-ai/haystack/issues/4108
        local_model: PromptModel = PromptModel(model_name_or_path=model.value,
                                               invocation_layer_class=HFLocalInvocationLayer,
                                               model_kwargs={"task_name": "text2text-generation"})
        return PromptNode(model_name_or_path=local_model, default_prompt_template=template.value)
