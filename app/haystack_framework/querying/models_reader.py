from enum import Enum


# Enum representing different reader models for question answering. Each enum member corresponds to a specific model
# identifier trained on different datasets and with varying model sizes. Additional models from Huggingface
# (https://huggingface.co/deepset/) can easily be incorporated by introducing a new enum entry.

# Different models:
# - RoBERTa (Robustly Optimized BERT pretraining Approach) is an extension of BERT introduced by Facebook in 2019.
#   RoBERTa removed the next sentence prediction (NSP) task, trained on more data, and used more training steps.
#   These optimizations resulted in a more robust model that outperforms BERT on various benchmarks.
# - DeBERTa (Decoding-enhanced BERT with Disentangled Attention) is another extension of BERT
#   that focuses on addressing attention-related issues. It introduced disentangled attention, which allows
#   the model to better focus on different aspects of the input, reducing interference and improving efficiency.
# - Gelectra, a German ELECTRA language model released in October 2020, is a collaborative effort between the creators
#   of the original German BERT and dbmdz BERT models. Although it offers valuable insights, it is advised to use
#   deepset/gbert-base for better base-sized model performance.

class ReaderModel(Enum):
    # Roberta-based model trained with Squad2 dataset for question answering.
    ROBERTA_SQUAD2_BASE_124M = "deepset/roberta-base-squad2"
    ROBERTA_SQUAD2_LARGE_354M = "deepset/roberta-large-squad2"

    # Deberta-based model trained with Squad2 dataset for question answering.
    DEBERTA_SQUAD2_BASE_184M = "deepset/deberta-v3-base-squad2"
    DEBERTA_SQUAD2_LARGE_434M = "deepset/deberta-v3-large-squad2"

    # Gelectra-based model trained with GermanQuAD dataset for german question answering.
    GELECTRA_GERMANQUAD_BASE_109M = "deepset/gelectra-base-germanquad"
    GELECTRA_GERMANQUAD_LARGE_335M = "deepset/gelectra-large-germanquad"
