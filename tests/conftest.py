import sys
import os
import json
import shutil
import tempfile

import pytest

# Add the src directory to sys.path so that modules can be imported
# the same way the project imports them (e.g. `from tusk.lexer import Lexer`).
SRC_DIR = os.path.join(os.path.dirname(__file__), os.pardir, "src")
sys.path.insert(0, os.path.abspath(SRC_DIR))

# The interpreter reads config.json from the cwd.  Create a minimal one
# inside a temporary directory so tests don't depend on the repo root.
_TEST_CONFIG = {
    "debug": False,
    "roles": {"owners": [], "admins": [], "developers": []},
    "startup_flags": [],
    "status": {"loop": []},
    "version": "0.0.1-test",
}


@pytest.fixture(autouse=True)
def _chdir_to_tmp(tmp_path, monkeypatch):
    """Run every test with cwd set to a temp dir that contains config.json."""
    cfg_path = tmp_path / "config.json"
    cfg_path.write_text(json.dumps(_TEST_CONFIG))
    monkeypatch.chdir(tmp_path)


class FakeBot:
    """Minimal stand-in for a discord.Client so the interpreter can be
    instantiated without connecting to Discord."""
    pass


@pytest.fixture
def fake_bot():
    return FakeBot()


@pytest.fixture
def make_interpreter(fake_bot):
    """Factory fixture: returns a ready-to-use Interpreter for a given script."""
    from tusk.interpreter import Interpreter

    def _make(text: str):
        interp = Interpreter()
        interp.setup(text=text, bot=fake_bot)
        return interp

    return _make
