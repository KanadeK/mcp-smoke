# CI Integration

Use `mcp-smoke` anywhere Python can run. The recommended pattern is to upload
the generated report directory as a CI artifact.

```yaml
- run: python -m pip install mcp-smoke
- run: mcp-smoke test examples/basic.yaml -o artifacts
- uses: actions/upload-artifact@v4
  with:
    name: mcp-smoke-report
    path: artifacts/
```

The repository Pages workflow uses GitHub's official artifact deployment
actions and never commits generated files back to `main`.
