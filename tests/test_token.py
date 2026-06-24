from tusk.token import Token


class _FakeInterpreter:
    pass


def _tok(type_: str, value: str) -> Token:
    return Token(type_, value, _FakeInterpreter())


class TestTokenInit:
    def test_stores_type_and_value(self):
        t = _tok("NUMBER", "42")
        assert t.type == "NUMBER"
        assert t.value == "42"

    def test_stores_interpreter_reference(self):
        interp = _FakeInterpreter()
        t = Token("STRING", "hello", interp)
        assert t.interpreter is interp

    def test_empty_value(self):
        t = _tok("ENDSCRIPT", "")
        assert t.type == "ENDSCRIPT"
        assert t.value == ""


class TestTokenRepr:
    def test_repr_format(self):
        t = _tok("KEYWORD", "set")
        assert repr(t) == "(KEYWORD:set)"

    def test_repr_number(self):
        t = _tok("NUMBER", "123")
        assert repr(t) == "(NUMBER:123)"

    def test_repr_empty_value(self):
        t = _tok("ENDSCRIPT", "")
        assert repr(t) == "(ENDSCRIPT:)"

    def test_repr_string_with_spaces(self):
        t = _tok("STRING", "hello world")
        assert repr(t) == "(STRING:hello world)"
