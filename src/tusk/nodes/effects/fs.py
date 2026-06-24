from tusk.node import Node
from tusk.token import Token
from tusk.nodes.expressions import ExpressionNode

import os

class ReadNode(Node):
    def __init__(self, token: Token):
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
        file_path = (await ExpressionNode(self.interpreter.next_token()).create()).value
        try:
            with open(file_path, "r") as f:
                self.value = f.read()
        except FileNotFoundError:
            self.interpreter.error("FileNotFound", f"File '{file_path}' does not exist")
        except PermissionError:
            self.interpreter.error("PermissionError", f"Permission denied reading file '{file_path}'")
        except OSError as e:
            self.interpreter.error("FileError", f"Error reading file '{file_path}': {e}")
        return self

class WriteNode(Node):
    def __init__(self, token: Token):
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
        text = (await ExpressionNode(self.interpreter.next_token()).create()).value
        self.interpreter.expect_token("KEYWORD:to")
        file_path = (await ExpressionNode(self.interpreter.next_token()).create()).value
        try:
            with open(file_path, "w") as f:
                f.write(str(text))
        except PermissionError:
            self.interpreter.error("PermissionError", f"Permission denied writing to file '{file_path}'")
        except OSError as e:
            self.interpreter.error("FileError", f"Error writing to file '{file_path}': {e}")
        return self

class RenameNode(Node):
    def __init__(self, token: Token):
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
        old_name = (await ExpressionNode(self.interpreter.next_token()).create()).value
        self.interpreter.expect_token("KEYWORD:to")
        new_name = (await ExpressionNode(self.interpreter.next_token()).create()).value
        try:
            os.rename(old_name, new_name)
        except FileNotFoundError:
            self.interpreter.error("FileNotFound", f"Cannot rename '{old_name}': file does not exist")
        except PermissionError:
            self.interpreter.error("PermissionError", f"Permission denied renaming '{old_name}'")
        except OSError as e:
            self.interpreter.error("FileError", f"Error renaming '{old_name}' to '{new_name}': {e}")
        self.value = new_name
        return self

