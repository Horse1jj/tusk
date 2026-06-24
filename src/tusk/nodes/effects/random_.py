from tusk.utils import BaseEffectNode

import random


class RandomNode(BaseEffectNode):
    async def create(self):
        typ = self.interpreter.next_token()
        if typ.value == "number":
            self.interpreter.expect_token("KEYWORD:between")
            num1 = await self.eval_next_expr()
            self.interpreter.expect_token("KEYWORD:and")
            num2 = await self.eval_next_expr()
            self.value = random.randint(num1, num2)
        elif typ.value == "item":
            self.interpreter.expect_token("KEYWORD:of")
            self.value = random.choice(await self.eval_next_expr())
        elif typ.value == "character":
            if self.interpreter.get_next_token().value == "of":
                self.interpreter.next_token()
                characters = await self.eval_next_expr()
                self.value = random.choice(characters)
            else:
                characters = "abcdefghijklmnopqrstuvwxyz1234567890!@#$%^&*()_+-=[]{}|;:,.<>?~"
                characters = characters+characters.upper()
                self.value = random.choice(characters)
        elif typ.value == "letter":
            self.value = random.choice("abcdefghijklmnopqrstuvwxyz")
        else:
            self.interpreter.error("InvalidRandomType", f"Invalid random type: {typ.value}")

        return self
