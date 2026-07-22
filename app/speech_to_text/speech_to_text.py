import whisper

from app import constants_system


class SpeechToTextModule:

    _PERMISSIBLE_SUFFIXES = ["mp3", "mp4", "mpeg", "m4a", "wav", "webm", "aac"]

    def __init__(self):
        self.model = whisper.load_model(constants_system.WHISPER_MODEL.value)

    def transcribe(self, file_path: str) -> str:
        if file_path.split(".")[-1] in self._PERMISSIBLE_SUFFIXES:
            return self.model.transcribe(file_path)["text"]
        else:
            return (f"Error, the file has the extension '{file_path.split('.')[-1]}', therefore it is not a valid "
                    f"audio file and cannot be processed. Accepted audio files are: "
                    f"{', '.join(self._PERMISSIBLE_SUFFIXES).strip()}.")
