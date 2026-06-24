from tusk.node import Node
from tusk.token import Token
from tusk.nodes.expressions import ExpressionNode

import os

SCRIPTS_DIR = os.path.abspath("scripts")

def _validate_path(path):
    resolved = os.path.abspath(path)
    if not resolved.startswith(SCRIPTS_DIR + os.sep) and resolved != SCRIPTS_DIR:
        raise PermissionError(f"Access denied: path '{path}' is outside the allowed 'scripts/' directory")
    return resolved

class ReadNode(Node):
    def __init__(self, token: Token):
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
        path = (await ExpressionNode(self.interpreter.next_token()).create()).value
        _validate_path(path)
        with open(path, "r") as f:
            self.value = f.read()
        return self

class WriteNode(Node):
    def __init__(self, token: Token):
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
        text = (await ExpressionNode(self.interpreter.next_token()).create()).value
        self.interpreter.expect_token("KEYWORD:to")
        file = (await ExpressionNode(self.interpreter.next_token()).create()).value
        _validate_path(file)
        with open(file, "w") as f:
            f.write(text)
        return self

class RenameNode(Node):
    def __init__(self, token: Token):
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
        old_name = (await ExpressionNode(self.interpreter.next_token()).create()).value
        self.interpreter.expect_token("KEYWORD:to")
        new_name = (await ExpressionNode(self.interpreter.next_token()).create()).value
        _validate_path(old_name)
        _validate_path(new_name)
        os.rename(old_name, new_name)
        self.value = new_name
        return self

