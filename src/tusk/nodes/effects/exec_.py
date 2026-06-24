from tusk.token import Token
from tusk.node import Node
from tusk.nodes.expressions import ExpressionNode

import json
import subprocess
import io
import sys


def _check_exec_allowed(interpreter, effect_name):
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
    except Exception:
        config = {}
    if not config.get("allow_exec", False):
        raise PermissionError(
            f"The '{effect_name}' effect is disabled. "
            f"Set '\"allow_exec\": true' in config.json to enable shell/python execution."
        )


class ShellNode(Node):
    def __init__(self, token: Token):
        from tusk.variable import types_
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
        _check_exec_allowed(self.interpreter, "shell")
        capture = False
        if self.interpreter.get_next_token().type == "KEYWORD" and self.interpreter.get_next_token().value == "capture":
            self.interpreter.next_token()
            capture = True
        
        cmd = str((await ExpressionNode(self.interpreter.next_token()).create()).value)
        if capture:
            self.value = subprocess.run(cmd, shell=True, text=True, capture_output=True, timeout=30).stdout
        else: 
            self.value = subprocess.check_output(cmd, shell=True, text=True, timeout=30)
            

        return self

class PythonNode(Node):
    def __init__(self, token: Token):
        from tusk.variable import types_
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
        _check_exec_allowed(self.interpreter, "python")
        capture = False
        if self.interpreter.get_next_token().type == "KEYWORD" and self.interpreter.get_next_token().value == "capture":
            self.interpreter.next_token()
            capture = True
        
        code = str((await ExpressionNode(self.interpreter.next_token()).create()).value)
        
        if capture:
            old_stdout = sys.stdout
            new_stdout = io.StringIO()
            sys.stdout = new_stdout
            
            try:
                exec(code)
                self.value = new_stdout.getvalue()
            except Exception as e:
                self.value = str(e)
            finally:
                sys.stdout = old_stdout
            
        else:
            exec(code)
            self.value = None
        return self

