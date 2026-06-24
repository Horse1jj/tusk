from tusk.utils import BaseEffectNode
from tusk.variable import types_


class ConvertNode(BaseEffectNode):
    async def create(self):
        val = await self.eval_next_expr()
        self.interpreter.expect_token("KEYWORD:to")
        self.value = types_[self.interpreter.next_token().value.upper()](val)
        return self