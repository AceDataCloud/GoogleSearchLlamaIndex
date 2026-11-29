# Google Search for LlamaIndex

Retrieve structured Google web, image, news, map, place, and video results with query and locale controls. [简体中文](readme/README_zh_Hans.md)

Install this package from the checked-out source with `python -m pip install .`.
The [releases page](https://github.com/AceDataCloud/GoogleSearchLlamaIndex/releases) hosts built distributions when available.

Copy your application API key from the [Applications console](https://platform.acedata.cloud/console/applications).
Set `ACEDATACLOUD_API_TOKEN` and allow /serp/google if the key restricts **Allowed APIs**.

```python
from llama_index.tools.google_search_acedatacloud import GoogleSearchToolSpec

spec = GoogleSearchToolSpec()
tools = {tool.metadata.name: tool for tool in spec.to_tool_list()}
result = tools["google_search"].call(query="LlamaIndex tools", country="us", language="en", number=3)
print(result.raw_output)
spec.close()
```

The request can consume credits. Read the response collections for the selected search type, such as the organic results for web search.
The corresponding `acall` methods support async LlamaIndex agents. Close the async client with `await spec.aclose()`.

[API guide](https://docs.acedata.cloud/en/guides/serp/serp_google) · [Offline consumer example](examples/offline.py)
