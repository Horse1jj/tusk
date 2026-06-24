import pytest
from tusk.token import Token
from tusk.interpreter import Interpreter
from tusk.variable import Variable


class _FakeBot:
    pass


def _make(text: str) -> Interpreter:
    interp = Interpreter()
    interp.setup(text=text, bot=_FakeBot())
    return interp


# ---------------------------------------------------------------------------
# Interpreter.__init__ / setup
# ---------------------------------------------------------------------------
class TestInterpreterSetup:
    def test_default_data_keys(self):
        interp = _make("42")
        assert "vars" in interp.data
        assert "funcs" in interp.data
        assert "local" in interp.data
        assert "events" in interp.data
        assert "async_tasks" in interp.data

    def test_tokens_populated(self):
        interp = _make("42")
        assert len(interp.tokens) > 0
        assert interp.tokens[-1].type == "ENDSCRIPT"

    def test_pos_starts_at_zero(self):
        interp = _make("42")
        assert interp.pos == 0

    def test_current_token_set(self):
        interp = _make("42")
        assert interp.current_token is interp.tokens[0]

    def test_return_value_default(self):
        interp = Interpreter()
        assert interp.return_value is True


# ---------------------------------------------------------------------------
# get_var
# ---------------------------------------------------------------------------
class TestGetVar:
    def test_get_existing_var(self):
        interp = _make("42")
        interp.data["vars"]["x"] = Variable("x", 10)
        result = interp.get_var("x")
        assert result.value == 10

    def test_get_var_with_token(self):
        interp = _make("42")
        interp.data["vars"]["y"] = Variable("y", "hello")
        tok = Token("IDENTIFIER", "y", interp)
        result = interp.get_var(tok)
        assert result.value == "hello"

    def test_get_undefined_var_raises(self):
        interp = _make("42")
        with pytest.raises(Exception, match="undefined"):
            interp.get_var("nonexistent")


# ---------------------------------------------------------------------------
# Token navigation
# ---------------------------------------------------------------------------
class TestTokenNavigation:
    def test_get_next_token(self):
        interp = _make("1 + 2")
        nxt = interp.get_next_token()
        assert nxt is interp.tokens[1]

    def test_get_next_token_at_end(self):
        interp = _make("42")
        # tokens: [NUMBER:42, ENDSCRIPT:]
        interp.pos = len(interp.tokens) - 1
        assert interp.get_next_token() is None

    def test_next_token_advances(self):
        interp = _make("1 + 2")
        first = interp.current_token
        interp.next_token()
        assert interp.current_token is not first
        assert interp.pos == 1

    def test_next_token_at_end_raises(self):
        interp = _make("42")
        interp.pos = len(interp.tokens) - 1
        with pytest.raises(Exception, match="Unfinished"):
            interp.next_token()

    def test_get_next_token_with_offset(self):
        interp = _make("1 + 2")
        # tokens: NUMBER OPERATOR NUMBER ENDSCRIPT
        t = interp.get_next_token(nx=1)
        assert t is interp.tokens[2]


# ---------------------------------------------------------------------------
# expect_token
# ---------------------------------------------------------------------------
class TestExpectToken:
    def test_expect_by_type(self):
        interp = _make("1 + 2")
        # current = NUMBER:1, next = OPERATOR:+
        result = interp.expect_token("OPERATOR")
        assert result.type == "OPERATOR"
        assert result.value == "+"

    def test_expect_by_value(self):
        interp = _make("set x to 5")
        # current = EFFECT:set, next = IDENTIFIER:x
        interp.next_token()  # now at x
        result = interp.expect_token("KEYWORD:to")
        assert result.value == "to"

    def test_expect_mismatch_calls_error(self):
        interp = _make("1 + 2")
        errors = []
        original_error = interp.error
        interp.error = lambda *args, **kwargs: errors.append(args)
        interp.expect_token("STRING")
        assert len(errors) > 0


# ---------------------------------------------------------------------------
# expect_tokens
# ---------------------------------------------------------------------------
class TestExpectTokens:
    def test_expect_multiple_tokens(self):
        interp = _make("1 + 2")
        result = interp.expect_tokens("OPERATOR;NUMBER")
        assert len(result) == 2
        assert result[0].type == "OPERATOR"
        assert result[1].type == "NUMBER"

    def test_expect_tokens_mismatch_raises(self):
        interp = _make("1 + 2")
        with pytest.raises(Exception):
            interp.expect_tokens("STRING;NUMBER")


# ---------------------------------------------------------------------------
# change_token_parent
# ---------------------------------------------------------------------------
class TestChangeTokenParent:
    def test_changes_interpreter_on_tokens(self):
        interp = _make("42")

        class OtherInterp:
            debug = False
            def debug_msg(self, *a, **kw): pass

        other = OtherInterp()
        new_tokens = interp.change_token_parent(other)
        for t in new_tokens:
            assert t.interpreter is other


# ---------------------------------------------------------------------------
# arrows_at_pos
# ---------------------------------------------------------------------------
class TestArrowsAtPos:
    def test_returns_string(self):
        interp = _make("set x to 5")
        result = interp.arrows_at_pos()
        assert isinstance(result, str)
        assert "^" in result

    def test_arrows_contain_caret(self):
        interp = _make("1 + 2")
        result = interp.arrows_at_pos()
        assert "^" in result


# ---------------------------------------------------------------------------
# error
# ---------------------------------------------------------------------------
class TestError:
    def test_error_prints_message(self, capsys):
        interp = _make("42")
        interp.error("TestError", "something broke")
        out = capsys.readouterr().out
        assert "TestError" in out
        assert "something broke" in out

    def test_error_with_notes(self, capsys):
        interp = _make("42")
        interp.error("TestError", "desc", notes=["hint1", "hint2"])
        out = capsys.readouterr().out
        assert "hint1" in out
        assert "hint2" in out


# ---------------------------------------------------------------------------
# compile
# ---------------------------------------------------------------------------
class TestCompile:
    @pytest.mark.asyncio
    async def test_compile_empty_returns_true(self):
        interp = _make("")
        # empty text produces just ENDSCRIPT
        result = await interp.compile()
        assert result is True

    @pytest.mark.asyncio
    async def test_compile_print(self, capsys):
        interp = _make('print "hello"')
        await interp.compile()
        out = capsys.readouterr().out
        assert "hello" in out

    @pytest.mark.asyncio
    async def test_compile_number_expression(self, capsys):
        interp = _make("print 42")
        await interp.compile()
        out = capsys.readouterr().out
        assert "42" in out

    @pytest.mark.asyncio
    async def test_compile_set_and_print(self, capsys):
        interp = _make('set x to 5\nprint x')
        await interp.compile()
        out = capsys.readouterr().out
        assert "5" in out

    @pytest.mark.asyncio
    async def test_compile_arithmetic(self, capsys):
        interp = _make("print 2 + 3")
        await interp.compile()
        out = capsys.readouterr().out
        assert "5" in out

    @pytest.mark.asyncio
    async def test_compile_string_concat(self, capsys):
        interp = _make('print "hello" + " world"')
        await interp.compile()
        out = capsys.readouterr().out
        assert "hello world" in out

    @pytest.mark.asyncio
    async def test_compile_return(self):
        interp = _make("return 42")
        await interp.compile()
        # compile() returns None after 'return' (break exits the while loop),
        # but the return value is stored in interp.return_value
        assert interp.return_value == 42

    @pytest.mark.asyncio
    async def test_compile_set_creates_variable(self):
        interp = _make('set myvar to "test"')
        await interp.compile()
        assert "myvar" in interp.data["vars"]

    @pytest.mark.asyncio
    async def test_compile_subtraction(self, capsys):
        interp = _make("print 10 - 3")
        await interp.compile()
        out = capsys.readouterr().out
        assert "7" in out

    @pytest.mark.asyncio
    async def test_compile_multiplication(self, capsys):
        interp = _make("print 4 * 3")
        await interp.compile()
        out = capsys.readouterr().out
        assert "12" in out

    @pytest.mark.asyncio
    async def test_compile_bool_print(self, capsys):
        interp = _make("print true")
        await interp.compile()
        out = capsys.readouterr().out
        assert "True" in out
