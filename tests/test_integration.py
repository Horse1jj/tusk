"""Integration tests that exercise the full lexer -> interpreter pipeline.

Note: the interpreter's compile() returns None after processing a `return`
statement (the `break` exits the while loop without a trailing return).
The actual return value is stored in ``interp.return_value``.
"""
import pytest
from tusk.interpreter import Interpreter


class _FakeBot:
    pass


def _make(text: str) -> Interpreter:
    interp = Interpreter()
    interp.setup(text=text, bot=_FakeBot())
    return interp


class TestVariableOperations:
    @pytest.mark.asyncio
    async def test_set_and_retrieve(self):
        interp = _make("set x to 10\nreturn x")
        await interp.compile()
        assert interp.return_value == 10

    @pytest.mark.asyncio
    async def test_set_string_variable(self):
        interp = _make('set name to "alice"\nreturn name')
        await interp.compile()
        assert interp.return_value == "alice"

    @pytest.mark.asyncio
    async def test_set_bool_variable(self):
        interp = _make("set flag to true\nreturn flag")
        await interp.compile()
        assert interp.return_value is True

    @pytest.mark.asyncio
    async def test_set_overwrites(self):
        interp = _make("set x to 1\nset x to 2\nreturn x")
        await interp.compile()
        assert interp.return_value == 2

    @pytest.mark.asyncio
    async def test_nothing_variable(self):
        interp = _make("set x to nothing\nreturn x")
        await interp.compile()
        assert interp.return_value is None


class TestArithmetic:
    @pytest.mark.asyncio
    async def test_addition(self):
        interp = _make("return 3 + 7")
        await interp.compile()
        assert interp.return_value == 10

    @pytest.mark.asyncio
    async def test_subtraction(self):
        interp = _make("return 10 - 4")
        await interp.compile()
        assert interp.return_value == 6

    @pytest.mark.asyncio
    async def test_multiplication(self):
        interp = _make("return 6 * 7")
        await interp.compile()
        assert interp.return_value == 42

    @pytest.mark.asyncio
    async def test_division(self):
        interp = _make("return 20 / 4")
        await interp.compile()
        assert interp.return_value == 5.0

    @pytest.mark.asyncio
    async def test_string_addition(self):
        interp = _make('return "hello" + " world"')
        await interp.compile()
        assert interp.return_value == "hello world"


class TestComparisons:
    @pytest.mark.asyncio
    async def test_less_than_true(self):
        interp = _make("return 1 < 2")
        await interp.compile()
        assert interp.return_value is True

    @pytest.mark.asyncio
    async def test_less_than_false(self):
        interp = _make("return 5 < 3")
        await interp.compile()
        assert interp.return_value is False

    @pytest.mark.asyncio
    async def test_greater_than(self):
        interp = _make("return 5 > 3")
        await interp.compile()
        assert interp.return_value is True

    @pytest.mark.asyncio
    async def test_equal(self):
        interp = _make("return 5 == 5")
        await interp.compile()
        assert interp.return_value is True

    @pytest.mark.asyncio
    async def test_not_equal(self):
        interp = _make("return 5 != 3")
        await interp.compile()
        assert interp.return_value is True

    @pytest.mark.asyncio
    async def test_is_comparison(self):
        interp = _make("return 5 is 5")
        await interp.compile()
        assert interp.return_value is True


class TestControlFlow:
    @pytest.mark.asyncio
    async def test_if_true(self, capsys):
        interp = _make('if true then\nprint "yes"\nend')
        await interp.compile()
        out = capsys.readouterr().out
        assert "yes" in out

    @pytest.mark.asyncio
    async def test_if_false_does_not_execute(self):
        interp = _make("set x to 1\nif false then\nset x to 2\nend\nreturn x")
        await interp.compile()
        assert interp.return_value == 1

    @pytest.mark.asyncio
    async def test_if_else_executes_else_branch(self):
        interp = _make("set x to 0\nif false then\nset x to 1\nelse\nset x to 2\nend\nreturn x")
        await interp.compile()
        assert interp.return_value == 2

    @pytest.mark.asyncio
    async def test_loop_times(self, capsys):
        interp = _make("loop 3 times\nprint 1\nend")
        await interp.compile()
        out = capsys.readouterr().out
        assert out.count("1") >= 3


class TestFunctions:
    @pytest.mark.asyncio
    async def test_function_definition_and_call(self, capsys):
        script = 'function greet that\nprint "hi"\nend\ngreet'
        interp = _make(script)
        await interp.compile()
        out = capsys.readouterr().out
        assert "hi" in out

    @pytest.mark.asyncio
    async def test_function_with_return(self):
        script = "function getval that\nreturn 99\nend\nset x to getval\nreturn x"
        interp = _make(script)
        await interp.compile()
        assert interp.return_value == 99


class TestConvert:
    @pytest.mark.asyncio
    async def test_convert_to_string(self):
        interp = _make("set x to convert 42 to STRING\nreturn x")
        await interp.compile()
        assert interp.return_value == "42"

    @pytest.mark.asyncio
    async def test_convert_to_number(self):
        interp = _make('set x to convert "5" to NUMBER\nreturn x')
        await interp.compile()
        assert interp.return_value == 5.0


class TestPrintVariousTypes:
    @pytest.mark.asyncio
    async def test_print_number(self, capsys):
        interp = _make("print 100")
        await interp.compile()
        assert "100" in capsys.readouterr().out

    @pytest.mark.asyncio
    async def test_print_string(self, capsys):
        interp = _make('print "test string"')
        await interp.compile()
        assert "test string" in capsys.readouterr().out

    @pytest.mark.asyncio
    async def test_print_bool(self, capsys):
        interp = _make("print false")
        await interp.compile()
        assert "False" in capsys.readouterr().out

    @pytest.mark.asyncio
    async def test_print_nothing(self, capsys):
        interp = _make("print nothing")
        await interp.compile()
        assert "None" in capsys.readouterr().out


class TestDictLiterals:
    @pytest.mark.asyncio
    async def test_empty_dict(self):
        interp = _make("set d to {}\nreturn d")
        await interp.compile()
        assert interp.return_value == {}

    @pytest.mark.asyncio
    async def test_dict_with_entries(self):
        interp = _make('set d to {"a": 1}\nreturn d')
        await interp.compile()
        assert interp.return_value == {"a": 1}
