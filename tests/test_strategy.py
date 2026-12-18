import pytest
from core.file_strategy import (
    DocValidationStrategy,
    FileValidationStrategy,
    ImageValidationStrategy,
    PdfValidationStrategy,
    TaskFileValidator,
    TextValidationStrategy,
)


def test_file_validator_strategies():
    validator = TaskFileValidator()
    assert validator.classify("photo.png") == "Image"
    assert validator.classify("pic.JPG") == "Image"
    assert validator.classify("report.pdf") == "PDF"
    assert validator.classify("notes.txt") == "Text"
    assert validator.classify("doc.docx") == "Google Doc"
    assert validator.classify("legacy.doc") == "Google Doc"
    assert validator.classify("malware.exe") is None
    assert validator.classify("noext") is None
    assert validator.classify("") is None


def test_strategy_base_class_and_individual_strategies():
    base = FileValidationStrategy()
    with pytest.raises(NotImplementedError):
        base.can_handle("pdf")
    with pytest.raises(NotImplementedError):
        base.get_file_type()

    assert ImageValidationStrategy().can_handle("gif") is True
    assert PdfValidationStrategy().get_file_type() == "PDF"
    assert TextValidationStrategy().get_file_type() == "Text"
    assert DocValidationStrategy().can_handle("docx") is True
