import pytest

from pygrammalecte import (
    grammalecte_text,
    grammalecte_file,
    GrammalecteGrammarMessage,
    GrammalecteSpellingMessage,
)

_content = """\
Coucou, je veut du fromage.
Je sais coder en VHDL.
Le VHDL est est compliquer.
"""


def assert_messages(messages):
    message = next(messages)
    print(message)
    assert isinstance(message, GrammalecteGrammarMessage)
    assert message.line == 1
    assert message.start == 11
    assert message.end == 15
    assert message.rule == "g2__conj_je__b2_a1_1"
    assert message.message
    assert message.suggestions

    message = next(messages)
    print(message)
    assert isinstance(message, GrammalecteSpellingMessage)
    assert message.line == 2
    assert message.start == 17
    assert message.end == 21
    assert message.word == "VHDL"
    assert message.message == "Mot inconnu : VHDL"

    message = next(messages)
    print(message)
    message = next(messages)
    print(message)
    message = next(messages)
    print(message)

    with pytest.raises(StopIteration):
        next(messages)


def test_text():
    assert_messages(grammalecte_text(_content))


def test_file_path(tmp_path):
    tmp_file = tmp_path / "file.txt"
    tmp_file.write_text(_content, encoding="utf-8")

    assert_messages(grammalecte_file(tmp_file))


def test_file_path_as_a_string(tmp_path):
    tmp_file = tmp_path / "file.txt"
    tmp_file.write_text(_content, encoding="utf-8")

    assert_messages(grammalecte_file(str(tmp_file)))


def test_issue_10_text_with_newline_does_not_crash():
    # Regression test for issue #10: a text containing "\n" (several
    # paragraphs, some without any error) made Grammalecte return empty
    # strings for the clean paragraphs; joined with ",\n" these produced
    # invalid JSON (a trailing comma) and raised a JSONDecodeError.
    text = "Je suis un texte avec une erreure \nEt un deuxième texte"
    messages = list(grammalecte_text(text))
    spelling_words = [
        m.word for m in messages if isinstance(m, GrammalecteSpellingMessage)
    ]
    assert "erreure" in spelling_words


def test_text_without_any_error_returns_no_message():
    # A text without any error makes every paragraph "empty" on the
    # Grammalecte side (bEmptyIfNoErrors=True); the joined result must be
    # valid (empty) JSON rather than raise a JSONDecodeError.
    text = "Le ciel est bleu.\nLe chien aboie.\n"
    assert list(grammalecte_text(text)) == []
