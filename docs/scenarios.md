# Scenarios

Scenario files are YAML documents with three top-level sections:

- `server`
- `assertions`
- `scenarios`

Use assertions for capability contracts and scenario steps for behavior.

```yaml
assertions:
  require_tools:
    - ping

scenarios:
  - name: ping tool should return pong
    steps:
      - type: call_tool
        tool: ping
        arguments:
          message: hello
        expect:
          status: success
          jsonpath:
            "$.content[0].text": "pong: hello"
```
