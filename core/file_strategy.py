class FileValidationStrategy:
    def can_handle(self, ext):
        raise NotImplementedError

    def get_file_type(self):
        raise NotImplementedError


class ImageValidationStrategy(FileValidationStrategy):
    EXTENSIONS = {"png", "jpg", "jpeg", "gif"}

    def can_handle(self, ext):
        return ext.lower() in self.EXTENSIONS

    def get_file_type(self):
        return "Image"


class PdfValidationStrategy(FileValidationStrategy):
    def can_handle(self, ext):
        return ext.lower() == "pdf"

    def get_file_type(self):
        return "PDF"


class TextValidationStrategy(FileValidationStrategy):
    def can_handle(self, ext):
        return ext.lower() == "txt"

    def get_file_type(self):
        return "Text"


class DocValidationStrategy(FileValidationStrategy):
    EXTENSIONS = {"doc", "docx"}

    def can_handle(self, ext):
        return ext.lower() in self.EXTENSIONS

    def get_file_type(self):
        return "Google Doc"


class TaskFileValidator:
    def __init__(self, strategies=None):
        self.strategies = strategies or [
            ImageValidationStrategy(),
            PdfValidationStrategy(),
            TextValidationStrategy(),
            DocValidationStrategy(),
        ]

    def classify(self, filename):
        if not filename or "." not in filename:
            return None
        ext = filename.rsplit(".", 1)[1].lower()
        for strategy in self.strategies:
            if strategy.can_handle(ext):
                return strategy.get_file_type()
        return None
