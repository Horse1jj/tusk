from tusk.utils import BaseEffectNode, set_it_and_this
from tusk.nodes.base.name import NameNode
from tusk.variable import Variable, is_ordinal_number


class SetNode(BaseEffectNode):
    async def create(self):
        name = self.interpreter.next_token()
        if is_ordinal_number(name):
            n = is_ordinal_number(name)-1
            self.interpreter.expect_token("KEYWORD:item|KEYWORD:character")
            self.interpreter.expect_token("LOGIC:in")
            e = NameNode(self.interpreter.next_token())
            self.interpreter.expect_token("KEYWORD:to")
            e.value[n] = await self.eval_next_expr()
        else:
            n = (await NameNode(self.interpreter.current_token).create())

            self.interpreter.expect_token("KEYWORD:to")
            value = await self.eval_next_expr()
            if isinstance(value, Variable):
                value.name = n.name
                n.location[n.name] = value
                set_it_and_this(self.interpreter, value)
            else:
                n.location[n.name] = Variable(n.name, value)
                set_it_and_this(self.interpreter, value)
