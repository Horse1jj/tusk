from tusk.node import Node
from tusk.token import Token
import os
class ImportNode(Node):
    def __init__(self, token: Token):
        self.token = token

    async def create(self):
        from tusk.nodes.expressions import ExpressionNode
        from tusk.interpreter import Interpreter
        self.interpreter = self.token.interpreter

        file = (await ExpressionNode(self.interpreter.next_token()).create()).value
        if type(file) == str:
            file = file.replace(" ","").replace(".","/")
            if not file.endswith(".tusk"):
                file += ".tusk"
            if not file.startswith("scripts/"):
                file = "scripts/" + file
            elif not file.startswith("/scripts/"):
                file = "/scripts/" + file
            
            file_interpreter = Interpreter()
            try:
                file_interpreter.setup(file=file, bot=self.interpreter.bot)
            except FileNotFoundError:
                self.interpreter.error("ImportError", f"Cannot import '{file}': file does not exist", notes=["Check that the file path is correct and the file exists in the scripts directory"])
                return self
            try:
                await file_interpreter.compile()
            except Exception as e:
                self.interpreter.error("ImportError", f"Error compiling imported file '{file}': {e}", notes=["The script was not compiled correctly, fix the script before you import it"])
                return self
            self.interpreter.data["vars"].update(file_interpreter.data["vars"])
            self.interpreter.data["funcs"].update(file_interpreter.data["funcs"])

        else:
            self.interpreter.error("InvalidFile", f"Invalid file type, file should be a string path like 'library.tusk', 'example.tusk'")
        
            
            
            
