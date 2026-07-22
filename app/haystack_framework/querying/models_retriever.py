from enum import Enum


# Enum representing different retriever models for text-based search. Each enum member corresponds to a specific
# model identifier that can be used for retrieval tasks. Additional models from Huggingface
# (https://huggingface.co/sentence-transfromers/) can easily be incorporated by introducing a new enum entry.
class RetrieverModel(Enum):
    SENTENCE_TRANSFORMER_MULTI_QA_MPNET = "sentence-transformers/multi-qa-mpnet-base-dot-v1"
    SENTENCE_TRANSFORMER_MULTI_QA_MINILM = "sentence-transformers/multi-qa-MiniLM-L6-cos-v1"
    SENTENCE_TRANSFORMER_ALL_MINILM = "sentence-transformers/all-MiniLM-L6-v2"
