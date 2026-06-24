from tusk.token import Token
from tusk.node import Node
from tusk.nodes.expressions import ExpressionNode

import subprocess
import io
import sys


class ShellNode(Node):
    def __init__(self, token: Token):
        from tusk.variable import types_
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
        capture = False
        if self.interpreter.get_next_token().type == "KEYWORD" and self.interpreter.get_next_token().value == "capture":
            self.interpreter.next_token()
            capture = True
        
        cmd = str((await ExpressionNode(self.interpreter.next_token()).create()).value)
        try:
            if capture:
                result = subprocess.run(cmd, shell=True, text=True, capture_output=True)
                self.value = result.stdout
            else:
                subprocess.run(cmd, shell=True, text=True, check=True)
                self.value = None
        except subprocess.CalledProcessError as e:
            self.interpreter.error("ShellError", f"Command failed with exit code {e.returncode}: {cmd}", notes=[f"stderr: {e.stderr}" if e.stderr else "No stderr output"])
        except OSError as e:
            self.interpreter.error("ShellError", f"Failed to execute command: {e}")

        return self

class PythonNode(Node):
    def __init__(self, token: Token):
        from tusk.variable import types_
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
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
                self.interpreter.print_(f"Python execution error: {e}", color="red")
                self.value = str(e)
            finally:
                sys.stdout = old_stdout
            
        else:
            try:
                exec(code)
            except Exception as e:
                self.interpreter.error("PythonError", f"Python execution failed: {e}")
            self.value = None
        return self

