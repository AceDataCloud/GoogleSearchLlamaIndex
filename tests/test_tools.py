import json
import runpy
import socket
from pathlib import Path

import httpx
import pytest

from llama_index.tools.google_search_acedatacloud import GoogleSearchToolSpec

BASE_URL = "https://api.acedata.cloud"
SUBMIT = "/serp/google"


@pytest.fixture(autouse=True)
def forbid_socket(monkeypatch):
    def deny(*args, **kwargs):
        raise AssertionError("Unexpected network access")

    monkeypatch.setattr(socket, "getaddrinfo", deny)
    monkeypatch.setattr(socket.socket, "connect", deny)


@pytest.fixture
async def spec():
    tool_spec = GoogleSearchToolSpec(api_token="fixture-application-key")
    yield tool_spec
    tool_spec.close()
    await tool_spec.aclose()


async def test_offline_consumer():
    await runpy.run_path(str(Path(__file__).resolve().parents[1] / "examples" / "offline.py"))["main"]()


def test_application_key_validation(monkeypatch):
    monkeypatch.setenv("ACEDATACLOUD_API_TOKEN", "")
    with pytest.raises(ValueError, match="ACEDATACLOUD_API_TOKEN"):
        GoogleSearchToolSpec()
    with pytest.raises(ValueError, match="raw application API key"):
        GoogleSearchToolSpec(api_token="Bearer fixture-key")


def test_image_filters_and_empty_results(spec, respx_mock):
    endpoint = respx_mock.post(BASE_URL + SUBMIT).mock(return_value=httpx.Response(200, json={"images": []}))
    assert spec.google_search("lake", "images", date_range="w", image_size="large") == {"images": []}
    body = json.loads(endpoint.calls.last.request.content)
    assert body["range"] == "w" and body["image_size"] == "large"
    with pytest.raises(ValueError, match="image search"):
        spec.google_search("lake", "news", image_size="large")
    with pytest.raises(ValueError, match="between 1 and 100"):
        spec.google_search("lake", page=0)
    assert endpoint.call_count == 1


async def test_native_tool_schemas():
    tool_spec = GoogleSearchToolSpec(api_token="fixture-application-key")
    try:
        tools = tool_spec.to_tool_list()
        assert len(tools) == len(tool_spec.spec_functions)
        for tool in tools:
            schema = tool.metadata.get_parameters_dict()
            assert schema["properties"]
            assert not ({"api_token", "api_key", "token"} & schema["properties"].keys())
    finally:
        tool_spec.close()
        await tool_spec.aclose()
