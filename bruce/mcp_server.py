from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Callable

from .mcp_adapter import (
    bruce_analyze_sequence,
    bruce_capabilities,
    bruce_generate_range,
    bruce_get_trace,
    bruce_health,
    bruce_list_traces,
    bruce_optimize_expression,
    bruce_preview_linear_equation,
    bruce_preview_quadratic_equation,
    bruce_solve_linear_equation,
    bruce_solve_quadratic_equation,
    bruce_solve_rational_expression,
    bruce_solve_raw,
    bruce_solve_structured,
)


SERVER_NAME = "bruce-core-mcp"
SERVER_VERSION = "0.1.0"
PROTOCOL_VERSION = "2024-11-05"


def main() -> int:
    parser = argparse.ArgumentParser(description="BRUCE-CORE MCP stdio server")
    parser.add_argument("--trace-root", default="traces")
    args = parser.parse_args()
    server = BruceMCPServer(trace_root=Path(args.trace_root))
    server.serve()
    return 0


class BruceMCPServer:
    def __init__(self, trace_root: Path) -> None:
        self.trace_root = trace_root
        self._tools: dict[str, ToolHandler] = {
            "bruce_health": ToolHandler(
                description="Check that BRUCE and the MCP adapter are importable.",
                input_schema={"type": "object", "properties": {}, "additionalProperties": False},
                handler=lambda _args: bruce_health(),
            ),
            "bruce_capabilities": ToolHandler(
                description="Return BRUCE capabilities that are safe to claim.",
                input_schema={"type": "object", "properties": {}, "additionalProperties": False},
                handler=lambda _args: bruce_capabilities(),
            ),
            "bruce_solve_raw": ToolHandler(
                description="Pass raw user input to BruceCore.process and return only BRUCE result and trace.",
                input_schema={
                    "type": "object",
                    "required": ["query"],
                    "properties": {
                        "query": {"type": "string"},
                        "decimal_style": {"type": "string", "enum": ["auto", "dot", "comma"]},
                        "persist_trace": {"type": "boolean"},
                    },
                    "additionalProperties": False,
                },
                handler=lambda args: bruce_solve_raw(args, trace_root=self.trace_root),
            ),
            "bruce_solve_structured": ToolHandler(
                description="Pass normalized Codex-prepared arithmetic input to BRUCE.",
                input_schema={
                    "type": "object",
                    "required": [
                        "original_user_query",
                        "task_type",
                        "normalized_expression",
                        "operation_hint",
                        "language",
                        "requested_output",
                    ],
                    "properties": {
                        "original_user_query": {"type": "string"},
                        "task_type": {"type": "string", "enum": ["arithmetic"]},
                        "normalized_expression": {"type": "string"},
                        "operation_hint": {"type": "string"},
                        "language": {"type": "string", "enum": ["de", "en", "auto"]},
                        "requested_output": {"type": "string", "enum": ["result", "explanation", "trace"]},
                        "decimal_style": {"type": "string", "enum": ["auto", "dot", "comma"]},
                        "persist_trace": {"type": "boolean"},
                    },
                    "additionalProperties": False,
                },
                handler=lambda args: bruce_solve_structured(args, trace_root=self.trace_root),
            ),
            "bruce_analyze_sequence": ToolHandler(
                description="Analyze a numeric sequence with deterministic BRUCE sequence pattern rules.",
                input_schema={
                    "type": "object",
                    "required": ["sequence"],
                    "properties": {
                        "sequence": {"type": "array", "items": {"type": "number"}},
                        "next_values": {"type": "integer", "minimum": 0, "maximum": 50},
                        "max_patterns": {"type": "integer", "minimum": 1, "maximum": 50},
                    },
                    "additionalProperties": False,
                },
                handler=lambda args: bruce_analyze_sequence(args),
            ),
            "bruce_generate_range": ToolHandler(
                description="Generate an inclusive integer range deterministically.",
                input_schema={
                    "type": "object",
                    "required": ["start", "stop", "step"],
                    "properties": {
                        "start": {"type": "integer"},
                        "stop": {"type": "integer"},
                        "step": {"type": "integer"},
                    },
                    "additionalProperties": False,
                },
                handler=lambda args: bruce_generate_range(args),
            ),
            "bruce_optimize_expression": ToolHandler(
                description="Optimize supported deterministic arithmetic expressions.",
                input_schema={
                    "type": "object",
                    "required": ["expression"],
                    "properties": {"expression": {"type": "string"}},
                    "additionalProperties": False,
                },
                handler=lambda args: bruce_optimize_expression(args),
            ),
            "bruce_solve_rational_expression": ToolHandler(
                description="Evaluate exact rational arithmetic with Fraction-backed BRUCE trace output.",
                input_schema={
                    "type": "object",
                    "required": ["expression"],
                    "properties": {
                        "expression": {"type": "string"},
                        "persist_trace": {"type": "boolean"},
                    },
                    "additionalProperties": False,
                },
                handler=lambda args: bruce_solve_rational_expression(args, trace_root=self.trace_root),
            ),
            "bruce_preview_linear_equation": ToolHandler(
                description="Recognize simple linear equation candidates without solving them.",
                input_schema={
                    "type": "object",
                    "required": ["expression"],
                    "properties": {
                        "expression": {"type": "string"},
                        "persist_trace": {"type": "boolean"},
                    },
                    "additionalProperties": False,
                },
                handler=lambda args: bruce_preview_linear_equation(args, trace_root=self.trace_root),
            ),
            "bruce_solve_linear_equation": ToolHandler(
                description="Solve supported single-variable linear equations with exact Fraction verification.",
                input_schema={
                    "type": "object",
                    "required": ["expression"],
                    "properties": {
                        "expression": {"type": "string"},
                        "persist_trace": {"type": "boolean"},
                    },
                    "additionalProperties": False,
                },
                handler=lambda args: bruce_solve_linear_equation(args, trace_root=self.trace_root),
            ),
            "bruce_preview_quadratic_equation": ToolHandler(
                description="Recognize quadratic equation candidates without solving them.",
                input_schema={
                    "type": "object",
                    "required": ["expression"],
                    "properties": {
                        "expression": {"type": "string"},
                        "persist_trace": {"type": "boolean"},
                    },
                    "additionalProperties": False,
                },
                handler=lambda args: bruce_preview_quadratic_equation(args, trace_root=self.trace_root),
            ),
            "bruce_solve_quadratic_equation": ToolHandler(
                description="Solve supported quadratic equations with exact rational roots and substitution verification.",
                input_schema={
                    "type": "object",
                    "required": ["expression"],
                    "properties": {
                        "expression": {"type": "string"},
                        "persist_trace": {"type": "boolean"},
                    },
                    "additionalProperties": False,
                },
                handler=lambda args: bruce_solve_quadratic_equation(args, trace_root=self.trace_root),
            ),
            "bruce_get_trace": ToolHandler(
                description="Load a BRUCE trace by trace_id from inside trace_root.",
                input_schema={
                    "type": "object",
                    "required": ["trace_id"],
                    "properties": {"trace_id": {"type": "string"}},
                    "additionalProperties": False,
                },
                handler=lambda args: bruce_get_trace(args, trace_root=self.trace_root),
            ),
            "bruce_list_traces": ToolHandler(
                description="List BRUCE trace records with strict limit validation.",
                input_schema={
                    "type": "object",
                    "properties": {
                        "status": {"type": "string", "enum": ["success", "safe_shutdown", "processing"]},
                        "limit": {"type": "integer", "minimum": 1, "maximum": 100},
                    },
                    "additionalProperties": False,
                },
                handler=lambda args: bruce_list_traces(args, trace_root=self.trace_root),
            ),
        }

    def serve(self) -> None:
        while True:
            message = _read_message(sys.stdin.buffer)
            if message is None:
                return
            response = self.handle(message)
            if response is not None:
                _write_message(sys.stdout.buffer, response)

    def handle(self, message: dict[str, Any]) -> dict[str, Any] | None:
        method = message.get("method")
        message_id = message.get("id")
        if method == "notifications/initialized":
            return None
        if method == "initialize":
            return _result(
                message_id,
                {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
                },
            )
        if method == "tools/list":
            return _result(
                message_id,
                {
                    "tools": [
                        {
                            "name": name,
                            "description": tool.description,
                            "inputSchema": tool.input_schema,
                        }
                        for name, tool in self._tools.items()
                    ]
                },
            )
        if method == "tools/call":
            params = message.get("params") if isinstance(message.get("params"), dict) else {}
            name = params.get("name")
            arguments = params.get("arguments")
            if not isinstance(name, str) or name not in self._tools:
                return _error(message_id, -32602, "Unknown tool")
            if arguments is None:
                arguments = {}
            if not isinstance(arguments, dict):
                return _error(message_id, -32602, "Tool arguments must be an object")
            tool_result = self._tools[name].handler(arguments)
            return _result(message_id, _tool_response(tool_result))
        if message_id is None:
            return None
        return _error(message_id, -32601, "Method not found")


class ToolHandler:
    def __init__(
        self,
        description: str,
        input_schema: dict[str, Any],
        handler: Callable[[dict[str, Any]], dict[str, Any]],
    ) -> None:
        self.description = description
        self.input_schema = input_schema
        self.handler = handler


def _tool_response(payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "content": [
            {
                "type": "text",
                "text": json.dumps(payload, ensure_ascii=False, indent=2),
            }
        ],
        "isError": payload.get("status") == "invalid_request",
    }


def _result(message_id: Any, result: dict[str, Any]) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": message_id, "result": result}


def _error(message_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": message_id, "error": {"code": code, "message": message}}


def _read_message(stream: Any) -> dict[str, Any] | None:
    headers: dict[str, str] = {}
    while True:
        line = stream.readline()
        if line == b"":
            return None
        line_text = line.decode("ascii", errors="strict").strip()
        if not line_text:
            break
        key, _, value = line_text.partition(":")
        headers[key.lower()] = value.strip()
    content_length = int(headers.get("content-length", "0"))
    if content_length <= 0:
        return None
    body = stream.read(content_length)
    return json.loads(body.decode("utf-8"))


def _write_message(stream: Any, message: dict[str, Any]) -> None:
    body = json.dumps(message, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    stream.write(f"Content-Length: {len(body)}\r\n\r\n".encode("ascii"))
    stream.write(body)
    stream.flush()


if __name__ == "__main__":
    raise SystemExit(main())
