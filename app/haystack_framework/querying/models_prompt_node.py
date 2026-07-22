from enum import Enum


# Enums to define PromptNode models and templates. Which model and template are used is specified in constants_system.

# FLAN-T5 is an enhanced version of T5 that has been finetuned in a mixture of tasks. FLAN (Finetuned LAnguage Net)
# improves the effectiveness of zero-shot learning and thus makes it easier to deal with the unknown.
# Model sizes are 0: small model (80m), 1: base model (250m), 2: large model (750m), 3: xl model (3B)
# Learn more about FLAN-T5:
# https://huggingface.co/docs/transformers/model_doc/flan-t5
# https://medium.com/@koki_noda/try-language-models-with-python-google-ais-flan-t5-ba72318d3be6
class PromptNodeModel(Enum):
    FLAN_T5_SMALL_80M = "google/flan-t5-small"
    FLAN_T5_BASE_250M = "google/flan-t5-base"
    FLAN_T5_LARGE_750M = "google/flan-t5-large"
    FLAN_T5_XL_3B = "google/flan-t5-xl"


# Important: All template Strings need the placeholders "query" and "answer"
class PromptNodeTemplate(Enum):
    FIRST = "Provide a whole sentence in which you explain the question. Q: {query}, A: {answer}"
    SECOND = ("Create a concise and informative answer sentence (no more than 50 words) for a given question-answer "
              "pair based solely on the given information. You must only use information from the given inputs. Use "
              "an unbiased and journalistic tone. Do not repeat text. Question: {query}; Answer: {answer}")
    THIRD = "Provide a detailed explanation. Do not repeat text. Q: {query}, A: {answer}"
