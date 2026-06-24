from tusk.node import Node
from tusk.token import Token


class BaseEffectNode(Node):
    """Base class for all effect/action nodes, eliminating repeated __init__ boilerplate."""

    def __init__(self, token: Token):
        self.token = token
        self.interpreter = token.interpreter

    async def eval_next_expr(self, rules=None):
        """Evaluate the next token as an expression and return its value."""
        from tusk.nodes.expressions import ExpressionNode
        if rules:
            return (await ExpressionNode(self.interpreter.next_token(), rules=rules).create()).value
        return (await ExpressionNode(self.interpreter.next_token()).create()).value

    async def eval_token_expr(self, token, rules=None):
        """Evaluate a specific token as an expression and return its value."""
        from tusk.nodes.expressions import ExpressionNode
        if rules:
            return (await ExpressionNode(token, rules=rules).create()).value
        return (await ExpressionNode(token).create()).value

    def check_capture(self):
        """Check if the next token is the 'capture' keyword and consume it.

        Used by shell/python execution nodes.
        Returns True if capture mode is requested.
        """
        if (self.interpreter.get_next_token().type == "KEYWORD"
                and self.interpreter.get_next_token().value == "capture"):
            self.interpreter.next_token()
            return True
        return False


def collect_token_block(interpreter, target_interpreter):
    """Collect tokens until a matching ENDSTRUCTURE is found, handling nested structures.

    Used by function definitions and similar constructs that need to gather
    a block of tokens delimited by structure/end pairs.

    Returns the list of collected tokens (without the ENDSCRIPT sentinel).
    """
    tokens = []
    internal_structure_count = 0

    while True:
        nxt_tkn = interpreter.get_next_token()
        if nxt_tkn is None:
            interpreter.error(
                "SyntaxError",
                "Unexpected end of file in block definition",
                notes=["Make sure your block has an 'end' token"],
            )
            return tokens

        if nxt_tkn.type == "STRUCTURE":
            internal_structure_count += 1
            tkn_to_append = interpreter.next_token()
            tkn_to_append.interpreter = target_interpreter
            tokens.append(tkn_to_append)
        elif nxt_tkn.type == "ENDSTRUCTURE":
            if internal_structure_count == 0:
                interpreter.next_token()
                break
            else:
                tkn_to_append = interpreter.next_token()
                tkn_to_append.interpreter = target_interpreter
                tokens.append(tkn_to_append)
                internal_structure_count -= 1
        else:
            tkn_to_append = interpreter.next_token()
            tkn_to_append.interpreter = target_interpreter
            tokens.append(tkn_to_append)

    tokens.append(Token("ENDSCRIPT", "", interpreter))
    return tokens


def parse_request_params(interpreter, data):
    """Parse 'with' keyword followed by key-value pairs for HTTP requests.

    Mutates `data` dict in place. Handles patterns like:
        with headers as {...} and json as {...}
    """
    from tusk.nodes.expressions import ExpressionNode

    if (interpreter.get_next_token().type == "KEYWORD"
            and interpreter.get_next_token().value == "with"):
        interpreter.next_token()
        while interpreter.get_next_token().value in data.keys():
            name = interpreter.next_token().value.replace(" ", "")
            interpreter.expect_token("KEYWORD:as")
            data[name] = (ExpressionNode(interpreter.next_token()))
            if interpreter.get_next_token().value == "and":
                interpreter.next_token()
            else:
                break
    return data


async def parse_request_params_async(interpreter, data):
    """Async version: parse 'with' keyword followed by key-value pairs for HTTP requests.

    Mutates `data` dict in place.
    """
    from tusk.nodes.expressions import ExpressionNode

    if (interpreter.get_next_token().type == "KEYWORD"
            and interpreter.get_next_token().value == "with"):
        interpreter.next_token()
        while interpreter.get_next_token().value in data.keys():
            name = interpreter.next_token().value.replace(" ", "")
            interpreter.expect_token("KEYWORD:as")
            data[name] = (await ExpressionNode(interpreter.next_token()).create()).value
            if interpreter.get_next_token().value == "and":
                interpreter.next_token()
            else:
                break
    return data


DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/104.0.5112.79 Safari/537.36"
)


def process_headers(data):
    """Normalize request headers: strip spaces from origin, set default user-agent.

    Mutates `data` dict in place.
    """
    if "headers" in data and data["headers"]:
        headers = data["headers"]
        if "origin" in headers:
            headers["origin"] = headers["origin"].replace(" ", "")
        if "user-agent" in headers:
            headers["user-agent"] = DEFAULT_USER_AGENT
    return data


async def lookup_discord_object(bot, name, obj_type, interpreter):
    """Look up a Discord object by int ID or string name.

    Supports: channel, server/guild, user.
    Returns the corresponding TuSK class instance, or None if not found.
    """
    from tusk.discord_classes import ChannelClass, GuildClass, UserClass
    import discord

    if obj_type == "channel":
        if type(name) == int:
            return ChannelClass(await bot.fetch_channel(int(name)))
        elif type(name) == str:
            for guild in bot.guilds:
                channel = discord.utils.get(guild.channels, name=name)
                if channel:
                    return ChannelClass(channel)
            interpreter.error("ChannelNotFound", f"Channel with name '{name}' not found")
            return None

    elif obj_type in ["server", "guild"]:
        if type(name) == int:
            return GuildClass(await bot.fetch_guild(int(name)))
        elif type(name) == str:
            for guild in bot.guilds:
                if guild.name.lower() == name.lower():
                    return GuildClass(guild)
            interpreter.error("GuildNotFound", f"Guild with name '{name}' not found")
            return None

    elif obj_type == "user":
        if type(name) == int:
            return UserClass(await bot.fetch_user(int(name)))
        elif type(name) == str:
            for user in bot.users:
                if user.name.lower() == name.lower():
                    return UserClass(user)
            interpreter.error("UserNotFound", f"User with name '{name}' not found")
            return None

    return None


def set_it_and_this(interpreter, value):
    """Set the 'it' and 'this' convenience variables after an assignment."""
    interpreter.data["vars"]["it"] = value
    interpreter.data["vars"]["this"] = value
