class AIServiceError(Exception):

    def __init__(self, detail: str):
        self.detail = detail

class RetrievalError(Exception):

    def __init__(self, detail: str):
        self.detail = detail

class ClassificationError(Exception):

    def __init__(self, detail: str):
            self.detail = detail

