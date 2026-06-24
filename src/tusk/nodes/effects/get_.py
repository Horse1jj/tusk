from tusk.utils import BaseEffectNode, lookup_discord_object
from tusk.discord_classes import to_tusk_object, to_discord_object

import discord


class GetNode(BaseEffectNode):
    async def create(self):
        e = self.interpreter.expect_token("KEYWORD:item|KEYWORD:character|KEYWORD:channel|KEYWORD:server|KEYWORD:user|KEYWORD:message|KEYWORD:role|KEYWORD:emoji|STRING")
        if e.type == "STRING":
            self.interpreter.expect_token("LOGIC:in")
            list_ = await self.eval_next_expr()
            print(list_)
            if type(list_) == str:
                self.value = list_.index(e.value)
            elif type(list_) == list:
                self.value = list_.index(e.value)
            elif type(list_) == dict:
                self.value = list_[e.value]
            else:
                raise Exception(f"get requires <string> or <list> or <dict> not {type(list_)}")
        elif e.value in ["item","character"]:
            self.interpreter.expect_token("KEYWORD:number")
            index = await self.eval_next_expr()
            self.interpreter.expect_token("KEYWORD:of")
            list_ = await self.eval_next_expr()
            if type(list_) == str:
                self.value = list_[int(index)-1]
            elif type(list_) == list:
                self.value = list_[int(index)-1]
            else:
                raise Exception(f"get requires <string> or <list> not {type(list_)}")
            return self
        elif e.value in ["channel","server","member","user","message","role","emoji"]:
            bot:discord.Client = self.interpreter.bot
            name = await self.eval_next_expr()
            if e.value in ["channel", "server", "user"]:
                obj_type = "guild" if e.value == "server" else e.value
                self.value = await lookup_discord_object(bot, name, obj_type, self.interpreter)
            elif e.value == "message":
                from tusk.discord_classes import MessageClass
                if type(name) == int:
                    if self.interpreter.get_next_token().type == "LOGIC" and self.interpreter.get_next_token().value == "in":
                        self.interpreter.expect_token("KEYWORD:channel")
                        channel = await to_discord_object(self.interpreter.bot, await self.eval_next_expr(), "channel")
                        self.value = MessageClass(await channel.fetch_message(int(name)))
                    else:
                        for channel in self.interpreter.bot.channels:
                            message = discord.utils.get(channel.messages, content=name)
                            if message:
                                self.value = MessageClass(message)
                                break
                        else:
                            self.interpreter.error("MessageNotFound", f"Message with id '{name}' not found")
                elif type(name) == str:
                    for channel in self.interpreter.bot.channels:
                        message = discord.utils.get(channel.messages, content=name)
                        if message:
                            self.value = MessageClass(message)
                            break
                    else:
                        self.interpreter.error("MessageNotFound", f"Message with content '{name}' not found")
            elif e.value == "role":
                from tusk.discord_classes import RoleClass
                if type(name) == int:
                    self.value = RoleClass(await self.interpreter.bot.fetch_role(int(name)))
                elif type(name) == str:
                    self.interpreter.expect_token("LOGIC:in")
                    server = await to_discord_object(self.interpreter.bot, await self.eval_next_expr(), "guild")
                    for role in server.roles:
                        if role.name.lower() == name.lower():
                            self.value = RoleClass(role)
                            break
                    else:
                        self.interpreter.error("RoleNotFound", f"Role with name '{name}' not found")
            elif e.value == "emoji":
                from tusk.discord_classes import EmojiClass
                if type(name) == int:
                    self.interpreter.expect_token("LOGIC:in")
                    server = await to_discord_object(self.interpreter.bot, await self.eval_next_expr(), "guild")
                    for emoji in server.emojis:
                        if emoji.id == name:
                            self.value = EmojiClass(emoji)
                            break
                    else:
                        self.interpreter.error("EmojiNotFound", f"Emoji with id '{str(name)}' not found")
                elif type(name) == str:
                    self.interpreter.expect_token("LOGIC:in")
                    server = await to_discord_object(self.interpreter.bot, await self.eval_next_expr(), "guild")
                    for emoji in server.emojis:
                        if emoji.name.lower() == name.lower():
                            self.value = EmojiClass(emoji)
                            break
                    else:
                        self.interpreter.error("EmojiNotFound", f"Emoji with name '{name}' not found")
            else:
                raise Exception(f"get requires <int> or <str> not {type(name)}")
        return self