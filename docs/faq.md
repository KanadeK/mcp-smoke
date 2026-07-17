# FAQ

## Is this a replacement for MCP Inspector?

No. Inspector is excellent for manual debugging. `mcp-smoke` is designed for
repeatable CI checks, release gates, and report artifacts.

## Does the first release support every server shape?

No. The first release focuses on framed stdio and simple HTTP JSON-RPC message
endpoints. SSE deployments are represented through their paired POST endpoint.

## What happens on failure?

The CLI exits with code `1`, writes reports, and leaves enough JSON detail for
CI logs or follow-up automation.
