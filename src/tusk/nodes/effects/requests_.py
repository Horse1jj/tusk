from tusk.utils import BaseEffectNode, parse_request_params_async, process_headers, DEFAULT_USER_AGENT
from tusk.variable import Variable

import requests


class Reponse(Variable):
    def __init__(self, response: requests.Response):
        self.name = "reponse"

        self.properties = {
            "status_code": response.status_code,
            "headers": response.headers,
            "content": response.content,
            "text": response.text,
            "url": response.url,
        }
        try:
            self.properties["json"] = response.json()
        except Exception:
            pass

        self.value = response.text


class RequestNode(BaseEffectNode):
    async def create(self):
        self.interpreter.debug_msg(self.token)
        url = await self.eval_next_expr()
        self.url = url.replace(" ", "")
        data = {
            "headers": {},
            "data": {},
            "json": {},
            "files": {},
            "params": {},
            "cookies": {},
        }

        typ = self.interpreter.next_token()

        if typ.type == "KEYWORD" and typ.value == "get":
            data = await parse_request_params_async(self.interpreter, data)
            process_headers(data)

            self.value = Reponse(requests.get(
                self.url, params=data["params"], files=data["files"],
                cookies=data["cookies"], headers=data["headers"], json=data["json"]
            ))

        elif typ.type == "KEYWORD" and typ.value == "post":
            data = await parse_request_params_async(self.interpreter, data)

            if "headers" in data and data["headers"]:
                if "origin" in data["headers"]:
                    data["headers"]["origin"] = data["headers"]["origin"].replace(" ", "")
                for i in data["headers"].copy().keys():
                    if "-" in i:
                        data["headers"][i.replace(" - ", "-")] = data["headers"][i]
                        data["headers"].pop(i)
                if "user-agent" in data["headers"]:
                    data["headers"]["user-agent"] = DEFAULT_USER_AGENT

            self.value = Reponse(requests.post(
                self.url, headers=data["headers"], json=data["json"]
            ))

        else:
            raise Exception(f"Invalid request type: {typ.value}")

        self.returned_var = None
        return self
