# LlamaIndex Google Search 工具

搜索 Google 网页、图片、新闻、地图、地点和视频，并设置语言、地区和分页。 [English](../README.md)

从源码目录运行 `python -m pip install .`。在[应用控制台](https://platform.acedata.cloud/console/applications)复制应用 API Key 并设置 `ACEDATACLOUD_API_TOKEN`。
如 API Key 限制调用范围，请勾选 /serp/google。

通过 `from llama_index.tools.google_search_acedatacloud import GoogleSearchToolSpec` 导入。
实例化后调用 `to_tool_list()` 注册到 LlamaIndex，再使用 `google_search`。
调用可能消耗积分。运行示例见[英文说明](../README.md)和[离线脚本](../examples/offline.py)。
