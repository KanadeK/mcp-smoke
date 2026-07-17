from mcp_smoke.jsonpath import read_jsonpath


def test_read_nested_jsonpath() -> None:
    data = {"content": [{"text": "pong"}]}

    assert read_jsonpath(data, "$.content[0].text") == "pong"
