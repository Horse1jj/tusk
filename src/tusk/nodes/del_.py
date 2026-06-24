from tusk.node import Node
from tusk.token import Token
from tusk.nodes.expressions import ExpressionNode
from tusk.discord_classes import to_discord_object
import os

class DelNode(Node):
    def __init__(self, token: Token):
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
        nxt_tkn = self.interpreter.next_token()
        if nxt_tkn.type == "KEYWORD" and nxt_tkn.value == "file":
            file_path = (await ExpressionNode(self.interpreter.next_token()).create()).value
            try:
                os.remove(file_path)
            except FileNotFoundError:
                self.interpreter.error("FileNotFound", f"Cannot delete file '{file_path}': file does not exist")
            except PermissionError:
                self.interpreter.error("PermissionError", f"Permission denied deleting file '{file_path}'")
            except OSError as e:
                self.interpreter.error("FileError", f"Error deleting file '{file_path}': {e}")
        elif nxt_tkn.type == "KEYWORD" and nxt_tkn.value == "folder":
            folder_path = (await ExpressionNode(self.interpreter.next_token()).create()).value
            try:
                os.rmdir(folder_path)
            except FileNotFoundError:
                self.interpreter.error("FileNotFound", f"Cannot delete folder '{folder_path}': folder does not exist")
            except OSError as e:
                self.interpreter.error("FileError", f"Error deleting folder '{folder_path}': {e}", notes=["The folder might not be empty. Only empty folders can be deleted."])
        elif nxt_tkn.type == "KEYWORD" and nxt_tkn.value == "variable":
            var_name = self.interpreter.next_token().value
            if var_name in self.interpreter.data["vars"]:
                self.interpreter.data["vars"].pop(var_name)
            else:
                self.interpreter.error("UndefinedVariable", f"Cannot delete variable '{var_name}': variable is not defined")
        elif nxt_tkn.type == "KEYWORD" and nxt_tkn.value == "message":
            message = (await ExpressionNode(self.interpreter.next_token()).create()).value
            message = await to_discord_object(self.interpreter.bot, message, "message")
            await message.delete()
        elif nxt_tkn.type == "KEYWORD" and nxt_tkn.value == "channel":
            channel = (await ExpressionNode(self.interpreter.next_token()).create()).value
            channel = await to_discord_object(self.interpreter.bot, channel, "channel")
            await channel.delete()
        elif nxt_tkn.type == "KEYWORD" and nxt_tkn.value == "category":
            category = (await ExpressionNode(self.interpreter.next_token()).create()).value
            category = await to_discord_object(self.interpreter.bot, category, "category")
            await category.delete()
        elif nxt_tkn.type == "KEYWORD" and nxt_tkn.value == "emoji":
            emoji = (await ExpressionNode(self.interpreter.next_token()).create()).value
            emoji = await to_discord_object(self.interpreter.bot, emoji, "emoji")
            await emoji.delete()
        else:
            self.interpreter.error("UnexpectedToken", f"Expected KEYWORD:file | KEYWORD:folder | KEYWORD:variable | KEYWORD:message | KEYWORD:channel | KEYWORD:category, got {nxt_tkn.value}")
        return self
