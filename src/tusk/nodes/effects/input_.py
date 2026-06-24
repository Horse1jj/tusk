from tusk.utils import BaseEffectNode


class InputNode(BaseEffectNode):
    async def create(self):
        self.value = input(await self.eval_next_expr())
        return self