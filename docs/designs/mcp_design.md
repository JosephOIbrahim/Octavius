# MCP Module Design — Human Interface

**Module:** `src/mcp/`
**Architecture Section:** §10
**Author:** ARCHITECT

---

## Module Purpose

MCP (Model Context Protocol) server for human interaction with Octavius. Exposes tools for formation management, stage inspection, and agent control over stdio transport.

## Files

- `server.py` — MCP tool registration over stdio
- `tools.py` — Tool implementations (start_formation, inspect_stage, etc.)
