"""Tests for mcp/tickets_server.py and how the plugin declares it. Offline: the server runs as a child process."""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERVER = ROOT / "mcp" / "tickets_server.py"
sys.path.insert(0, str(ROOT / "mcp"))

import tickets_server  # noqa: E402

FAKE = "demo-not-a-secret"


def exchange(messages, token):
    """Send newline-delimited JSON-RPC messages to a fresh server; return its responses and what it wrote to stderr."""
    env = {k: v for k, v in os.environ.items() if k != "TICKETS_API_TOKEN"}
    if token is not None:
        env["TICKETS_API_TOKEN"] = token
    run = subprocess.run([sys.executable, str(SERVER)], input="".join(json.dumps(m) + "\n" for m in messages),
                         capture_output=True, text=True, env=env, timeout=30)
    return [json.loads(line) for line in run.stdout.splitlines() if line.strip()], run.stderr


def call(rid, name, arguments):
    return {"jsonrpc": "2.0", "id": rid, "method": "tools/call", "params": {"name": name, "arguments": arguments}}


HELLO = [{"jsonrpc": "2.0", "id": 1, "method": "initialize",
          "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "test", "version": "0"}}},
         {"jsonrpc": "2.0", "method": "notifications/initialized"}]


class ServerTest(unittest.TestCase):
    def test_initialize_and_list_the_two_read_only_tools(self) -> None:
        out, _err = exchange(HELLO + [{"jsonrpc": "2.0", "id": 2, "method": "tools/list"}], FAKE)
        self.assertEqual([r["id"] for r in out], [1, 2])               # no answer to the notification
        self.assertEqual(out[0]["result"]["protocolVersion"], "2025-06-18")
        self.assertIn("tools", out[0]["result"]["capabilities"])
        tools = out[1]["result"]["tools"]
        self.assertEqual([t["name"] for t in tools], ["lookup_ticket", "list_tickets"])
        self.assertTrue(all(t["annotations"]["readOnlyHint"] for t in tools))

    def test_lookup_and_list_with_a_token(self) -> None:
        out, _err = exchange(HELLO + [call(2, "lookup_ticket", {"id": "kit-142"}),
                                      call(3, "list_tickets", {"status": "open"})], FAKE)
        found, listed = out[1]["result"], out[2]["result"]
        self.assertFalse(found["isError"])
        self.assertIn("KIT-142 · open · medium priority", found["content"][0]["text"])
        self.assertIn("Release notes skip commits without a ticket id", found["content"][0]["text"])
        self.assertFalse(listed["isError"])
        self.assertTrue(listed["content"][0]["text"].startswith("4 open tickets:"))

    def test_without_a_token_every_tool_says_what_to_set(self) -> None:
        for token in (None, "", "   ", "${user_config.api_token}"):
            out, _err = exchange(HELLO + [call(2, "lookup_ticket", {"id": "KIT-142"}),
                                          call(3, "list_tickets", {})], token)
            for r in out[1:]:
                self.assertTrue(r["result"]["isError"], token)
                self.assertIn("/plugin configure", r["result"]["content"][0]["text"])

    def test_the_token_is_never_written_out(self) -> None:
        messages = HELLO + [{"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
                            call(3, "lookup_ticket", {"id": "KIT-142"}), call(4, "list_tickets", {"status": "all"}),
                            call(5, "lookup_ticket", {"id": "KIT-999"}), call(6, "no_such_tool", {})]
        out, err = exchange(messages, FAKE)
        self.assertNotIn(FAKE, json.dumps(out))
        self.assertNotIn(FAKE, err)

    def test_errors(self) -> None:
        out, _err = exchange(HELLO + [call(2, "lookup_ticket", {"id": "KIT-999"}), call(3, "no_such_tool", {}),
                                      {"jsonrpc": "2.0", "id": 4, "method": "resources/list"}], FAKE)
        self.assertTrue(out[1]["result"]["isError"])
        self.assertIn("No ticket KIT-999", out[1]["result"]["content"][0]["text"])
        self.assertTrue(out[2]["result"]["isError"])
        self.assertEqual(out[3]["error"]["code"], -32601)

    def test_every_ticket_has_its_fields_and_a_kit_id(self) -> None:
        tickets = tickets_server.load_tickets()
        self.assertEqual(len({t["id"] for t in tickets}), len(tickets))
        for t in tickets:
            self.assertEqual(set(t), {"id", "title", "status", "priority", "component", "summary"})
            self.assertTrue(t["id"].startswith("KIT-"))
            self.assertIn(t["status"], tickets_server.STATUSES)


class DeclarationTest(unittest.TestCase):
    def test_the_manifest_names_the_server_list_and_a_sensitive_token(self) -> None:
        man = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
        self.assertEqual(man["mcpServers"], "./mcp/.mcp.json")
        option = man["userConfig"]["api_token"]
        self.assertEqual(set(option), {"type", "title", "description", "sensitive"})   # only documented fields
        self.assertEqual(option["type"], "string")
        self.assertIs(option["sensitive"], True)
        self.assertNotIn("default", option)

    def test_the_server_list_passes_the_token_through_user_config(self) -> None:
        servers = json.loads((ROOT / "mcp" / ".mcp.json").read_text())["mcpServers"]
        self.assertEqual(list(servers), ["tickets"])
        tickets = servers["tickets"]
        self.assertEqual(tickets["command"], "python3")
        self.assertEqual(tickets["args"], ["${CLAUDE_PLUGIN_ROOT}/mcp/tickets_server.py"])
        self.assertEqual(tickets["env"], {"TICKETS_API_TOKEN": "${user_config.api_token}"})

    def test_no_server_list_at_the_root(self) -> None:
        # the repository root is also a folder we run claude in: a .mcp.json there is its project server list
        self.assertFalse((ROOT / ".mcp.json").exists())


if __name__ == "__main__":
    unittest.main()
