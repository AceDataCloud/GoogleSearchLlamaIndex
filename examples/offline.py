"""Exercise an installed wheel with synthetic HTTP responses."""

import asyncio
import json
import socket
from importlib.metadata import version
from unittest.mock import patch

import httpx
import respx

from llama_index.tools.google_search_acedatacloud import GoogleSearchToolSpec

BASE_URL = "https://api.acedata.cloud"
SUBMIT = "/serp/google"
PAYLOAD = {"organic": [{"title": "LlamaIndex", "link": "https://example.test/docs"}]}
BODY = {"query": "LlamaIndex tools", "type": "search", "page": 1, "number": 3, "country": "us", "language": "en"}


async def main():
    with (
        patch.object(socket, "getaddrinfo", side_effect=AssertionError("DNS attempted")),
        patch.object(socket.socket, "connect", side_effect=AssertionError("Network attempted")),
        respx.mock(assert_all_mocked=True, assert_all_called=True) as mock,
    ):
        route = mock.post(BASE_URL + SUBMIT).mock(return_value=httpx.Response(200, json=PAYLOAD))
        spec = GoogleSearchToolSpec(api_token="fixture-application-key")
        try:
            tools = {tool.metadata.name: tool for tool in spec.to_tool_list()}
            assert list(tools) == ["google_search"]
            assert all("api_token" not in t.metadata.fn_schema.model_fields for t in tools.values())
            output = (
                tools["google_search"].call(query="LlamaIndex tools", country="us", language="en", number=3).raw_output
            )
            assert output == PAYLOAD
            assert (
                await tools["google_search"].acall(query="LlamaIndex tools", country="us", language="en", number=3)
            ).raw_output == PAYLOAD
            assert route.call_count == 2
            assert json.loads(route.calls.last.request.content) == BODY
            assert route.calls.last.request.headers["Authorization"] == "Bearer fixture-application-key"
        finally:
            spec.close()
            await spec.aclose()
    print("Mocked native LlamaIndex tools passed on Core", version("llama-index-core"))


if __name__ == "__main__":
    asyncio.run(main())
