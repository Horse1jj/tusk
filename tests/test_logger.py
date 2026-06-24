import json
from logger import cprint, debug_print


class TestCprint:
    def test_basic_output(self, capsys):
        cprint("hello")
        out = capsys.readouterr().out
        assert "hello" in out
        assert "[TUSK]" in out

    def test_custom_engine(self, capsys):
        cprint("msg", engine="myengine")
        out = capsys.readouterr().out
        assert "[MYENGINE]" in out

    def test_color_codes_present(self, capsys):
        cprint("colored", color="red")
        out = capsys.readouterr().out
        assert "\033[91m" in out
        assert "\033[0m" in out

    def test_multiple_args(self, capsys):
        cprint("a", "b", "c")
        out = capsys.readouterr().out
        assert "a b c" in out

    def test_numeric_args(self, capsys):
        cprint(1, 2, 3)
        out = capsys.readouterr().out
        assert "1 2 3" in out


class TestDebugPrint:
    def test_debug_enabled(self, capsys):
        debug_print("dbg msg", config={"debug": True})
        out = capsys.readouterr().out
        assert "dbg msg" in out
        assert "[DEBUG]" in out

    def test_debug_disabled(self, capsys):
        debug_print("hidden", config={"debug": False})
        out = capsys.readouterr().out
        assert out == ""
