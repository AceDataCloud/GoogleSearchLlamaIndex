"""Google Search native LlamaIndex tools."""

from __future__ import annotations

import os
from typing import Any, Literal, get_args

from acedatacloud import AceDataCloud, AsyncAceDataCloud
from llama_index.core.tools.tool_spec.base import BaseToolSpec

API_BASE = "https://api.acedata.cloud"


def _required(value: str, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must contain text")
    return value.strip()


def _token(api_token: str | None) -> str:
    token = _required(
        api_token if api_token is not None else os.environ.get("ACEDATACLOUD_API_TOKEN", ""),
        "ACEDATACLOUD_API_TOKEN",
    )
    if token.lower().startswith("bearer ") or token.startswith("platform-"):
        raise ValueError("Use the raw application API key from the Ace Data Cloud Applications console")
    return token


SEARCH_TYPES = Literal["search", "images", "news", "maps", "places", "videos"]
IMAGE_SIZES = Literal[
    "large", "medium", "icon", "2mp", "4mp", "6mp", "8mp", "10mp", "12mp", "15mp", "20mp", "40mp", "70mp"
]
DATE_RANGES = Literal["h", "d", "w", "m", "y", "qdr:h", "qdr:d", "qdr:w", "qdr:m", "qdr:y"]


def _search(
    query: str,
    search_type: SEARCH_TYPES,
    country: str | None,
    language: str | None,
    page: int,
    number: int,
    date_range: DATE_RANGES | None,
    image_size: IMAGE_SIZES | None,
) -> dict[str, Any]:
    if search_type not in get_args(SEARCH_TYPES):
        raise ValueError("Select a supported Google Search type")
    if any(type(value) is not int or not 1 <= value <= 100 for value in (page, number)):
        raise ValueError("page and number must be integers between 1 and 100")
    fields = {"query": _required(query, "query"), "type": search_type, "page": page, "number": number}
    if country is not None:
        fields["country"] = _required(country, "country")
    if language is not None:
        fields["language"] = _required(language, "language")
    if date_range is not None:
        if date_range not in get_args(DATE_RANGES):
            raise ValueError("Select a supported Google Search date range")
        fields["range"] = date_range
    if image_size is not None:
        if search_type != "images" or image_size not in get_args(IMAGE_SIZES):
            raise ValueError("Select a supported size for an image search")
        fields["image_size"] = image_size
    return fields


def _result(value: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(value, dict) or value.get("success") is False or value.get("error"):
        raise RuntimeError("Ace Data Cloud did not return a Google Search result")
    return value


class GoogleSearchToolSpec(BaseToolSpec):
    """Google Search via Ace Data Cloud."""

    spec_functions = [("google_search", "agoogle_search")]

    def __init__(self, api_token: str | None = None) -> None:
        token = _token(api_token)
        self._client = AceDataCloud(api_token=token, base_url=API_BASE, max_retries=0)
        self._async_client = AsyncAceDataCloud(api_token=token, base_url=API_BASE, max_retries=0)

    def close(self) -> None:
        """Close synchronous HTTP connections."""
        self._client.close()

    async def aclose(self) -> None:
        """Close asynchronous HTTP connections."""
        await self._async_client.close()

    def google_search(
        self,
        query: str,
        search_type: SEARCH_TYPES = "search",
        country: str | None = None,
        language: str | None = None,
        page: int = 1,
        number: int = 10,
        date_range: DATE_RANGES | None = None,
        image_size: IMAGE_SIZES | None = None,
    ) -> dict[str, Any]:
        """Run Google web, image, news, map, place, or video search and return the structured results.

        The request can consume credits. Country and language use Google locale codes.
        """
        request = _search(query, search_type, country, language, page, number, date_range, image_size)
        return _result(self._client.search.google(**request))

    async def agoogle_search(
        self,
        query: str,
        search_type: SEARCH_TYPES = "search",
        country: str | None = None,
        language: str | None = None,
        page: int = 1,
        number: int = 10,
        date_range: DATE_RANGES | None = None,
        image_size: IMAGE_SIZES | None = None,
    ) -> dict[str, Any]:
        """Run Google web, image, news, map, place, or video search and return the structured results.

        The request can consume credits. Country and language use Google locale codes.
        """
        request = _search(query, search_type, country, language, page, number, date_range, image_size)
        return _result(await self._async_client.search.google(**request))
