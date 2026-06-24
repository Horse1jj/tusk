from tusk.utils import BaseEffectNode

import subprocess
import io
import sys


class ShellNode(BaseEffectNode):
    async def create(self):
        capture = self.check_capture()
        cmd = str(await self.eval_next_expr())

        if capture:
            self.value = subprocess.run(cmd, shell=True, text=True)
        else:
            self.value = subprocess.check_output(cmd, shell=True, text=True)

        return self


class PythonNode(BaseEffectNode):
    async def create(self):
        capture = self.check_capture()
        code = str(await self.eval_next_expr())

        if capture:
            old_stdout = sys.stdout
            new_stdout = io.StringIO()
            sys.stdout = new_stdout

            try:
                exec(code)
                self.value = new_stdout.getvalue()
            except Exception as e:
                self.value = str(e)
            finally:
                sys.stdout = old_stdout
        else:
            exec(code)
            self.value = None
        return self

