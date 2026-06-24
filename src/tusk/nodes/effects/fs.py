from tusk.utils import BaseEffectNode

import os


class ReadNode(BaseEffectNode):
    async def create(self):
        with open(await self.eval_next_expr(), "r") as f:
            self.value = f.read()
        return self


class WriteNode(BaseEffectNode):
    async def create(self):
        text = await self.eval_next_expr()
        self.interpreter.expect_token("KEYWORD:to")
        file = await self.eval_next_expr()
        with open(file, "w") as f:
            f.write(text)
        return self


class RenameNode(BaseEffectNode):
    async def create(self):
        old_name = await self.eval_next_expr()
        self.interpreter.expect_token("KEYWORD:to")
        new_name = await self.eval_next_expr()
        os.rename(old_name, new_name)
        self.value = new_name
        return self

