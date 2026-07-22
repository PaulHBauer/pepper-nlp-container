from abc import ABC, abstractmethod


class Response(ABC):
    TYPE_ERROR = "error"
    TYPE_ANSWER = "answer"

    @abstractmethod
    def __init__(self, response_type: str, response_sentence: str):
        self.response_type = response_type
        self.response_sentence = response_sentence


class DetailedError(Response):

    def __init__(self, error_sentence):
        super().__init__(self.TYPE_ERROR, error_sentence)


class DetailedAnswer(Response):
    # Note: '_split_id' gets lost (= which passage on the page is this)

    def __init__(self, query: str, answer, answer_sentence: str):
        super().__init__(self.TYPE_ANSWER, answer_sentence)
        self.query = query
        self.answer_extracted = answer["answers"][0].answer
        self.document_name = answer["answers"][0].meta["name"]
        self.document_page = answer["answers"][0].meta["page"]
        self.context = answer["answers"][0].context
        self.score = answer["answers"][0].score
