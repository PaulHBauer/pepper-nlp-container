import os

from app.haystack_framework.querying.models_prompt_node import PromptNodeModel, PromptNodeTemplate
from app.haystack_framework.querying.models_reader import ReaderModel
from app.haystack_framework.querying.models_retriever import RetrieverModel
from app.speech_to_text.models_whisper import WhisperModel

# Recommendation for MLPC
# - Retriever:  SENTENCE_TRANSFORMER_MULTI_QA_MPNET,
#               RETRIEVER_MULTIHOP_BOOL = False
# - Reader:     ROBERTA_SQUAD2_LARGE_354M
# - PromptNode: PromptNodeModel.FLAN_T5_LARGE_750M

# Retriever
RETRIEVER_MODEL: RetrieverModel = RetrieverModel.SENTENCE_TRANSFORMER_MULTI_QA_MPNET
RETRIEVER_MULTIHOP_BOOL = False  # Recommended: False

# Reader
READER_MODEL: ReaderModel = ReaderModel.ROBERTA_SQUAD2_BASE_124M

# PromptNode
PROMPT_NODE_MODEL: PromptNodeModel = PromptNodeModel.FLAN_T5_SMALL_80M
PROMPT_NODE_TEMPLATE: PromptNodeTemplate = PromptNodeTemplate.SECOND

# Whisper
WHISPER_MODEL = WhisperModel.EN_TINY_39M

# REST API
# Credentials and the JWT signing key are read from environment variables in
# deployment. The defaults below are placeholders only — set real values via the
# environment (see template.env / docker-compose.yaml), never commit real secrets.
REST_AUTH_USERNAME = os.getenv("REST_AUTH_USERNAME", "admin")
REST_AUTH_PASSWORD = os.getenv("REST_AUTH_PASSWORD", "changeme")
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "changeme")
