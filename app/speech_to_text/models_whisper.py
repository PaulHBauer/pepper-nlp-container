from enum import Enum


# Enum representing different Whisper models for automatic speech recognition.
# A detailed description of the functionality can be found here: https://github.com/openai/whisper.

# Model comparisons:
# Index: Name (Parameter, VRAM, Speedup)
# 0: tiny   ( 39M, 1GB, 16x)
# 1: base   ( 74M, 1GB,  8x)
# 2: small  (244M, 2GB,  3x)
# 3: medium (769M, 5GB,  1x)
class WhisperModel(Enum):
    EN_TINY_39M = "tiny.en"
    EN_BASE_74M = "base.en"
    EN_SMALL_244M = "small.en"
    EN_MEDIUM_769M = "medium.en"
