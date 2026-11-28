#response.py

class Response:
    def __init__(self, is_success, value):
        self.is_success = is_success
        self.value = value

    def bind(self, func):
        if self.is_success:
            return func(self.value)
        return self