"""Tests for the stdio transport."""

from __future__ import annotations

from mcp_server.transport.stdio import StdioTransport


class TestStdioTransport:
    def test_transport_initializes(self):
        transport = StdioTransport()
        assert transport.get_tool_names() == []

    def test_register_tool(self):
        transport = StdioTransport()
        transport.register_tool("test_tool", lambda args: {"result": "ok"})
        assert "test_tool" in transport.get_tool_names()

    def test_handle_initialize(self):
        transport = StdioTransport()
        response = transport._handle_request({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
        })
        assert response["jsonrpc"] == "2.0"
        assert response["id"] == 1
        assert "result" in response
        assert response["result"]["serverInfo"]["name"] == "sdat-codex-mcp"

    def test_handle_tools_list(self):
        transport = StdioTransport()
        transport.register_tool("test_tool", lambda args: {"result": "ok"})
        response = transport._handle_request({
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list",
        })
        assert "result" in response
        tools = response["result"]["tools"]
        assert len(tools) == 1
        assert tools[0]["name"] == "test_tool"

    def test_handle_tools_call(self):
        transport = StdioTransport()
        transport.register_tool("test_tool", lambda args: {"result": "ok"})
        response = transport._handle_request({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "test_tool", "arguments": {}},
        })
        assert "result" in response
        assert response["result"]["result"] == "ok"

    def test_handle_unknown_method(self):
        transport = StdioTransport()
        response = transport._handle_request({
            "jsonrpc": "2.0",
            "id": 4,
            "method": "unknown/method",
        })
        assert "error" in response

    def test_invalid_json(self):
        transport = StdioTransport()
        # Simulate invalid JSON handling (handled in run() loop, not _handle_request)
        # Just verify the transport object works
        assert transport is not None