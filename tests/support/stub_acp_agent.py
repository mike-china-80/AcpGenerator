"""A stub ACP agent server (`vibe-acp` shape) for the end-to-end checks of another project.

It speaks the few ACP requests the console's client makes, answers every prompt with a final
message that ends in the `OUTCOME:` line, and records the prompt it received in
``<this folder>/prompts/<step>.txt``. For the `implement` step it commits one synthetic file in
its working directory, so a delivery has something to merge. Nothing here reads a key or the network.
"""

import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROMPTS = os.environ.get("STUB_ACP_PROMPTS") or os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "prompts")


def send(message):
    sys.stdout.write(json.dumps(message) + "\n")
    sys.stdout.flush()


def commit_greeting(cwd):
    path = os.path.join(cwd, "greeting.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("hello from the stub agent\n")
    for args in (["add", "--", "greeting.txt"],
                 ["-c", "user.name=Stub Agent", "-c", "user.email=stub@example.invalid",
                  "-c", "commit.gpgsign=false", "commit", "-q", "-m", "feat: add greeting"]):
        subprocess.run(["git", "-C", cwd, *args], check=True, capture_output=True)


def main():
    cwd = os.getcwd()
    for line in sys.stdin:
        try:
            message = json.loads(line)
        except ValueError:
            continue
        method, ident = message.get("method"), message.get("id")
        if method == "initialize":
            send({"jsonrpc": "2.0", "id": ident, "result": {"protocolVersion": 1, "agentCapabilities": {}}})
        elif method in ("session/new", "session/load"):
            send({"jsonrpc": "2.0", "id": ident, "result": {"sessionId": "stub-session"}})
        elif method == "session/prompt":
            blocks = (message.get("params") or {}).get("prompt") or []
            text = "\n".join(block.get("text", "") for block in blocks if isinstance(block, dict))
            found = re.search(r"orchestration step: ([a-z-]+)", text)
            step = found.group(1) if found else "unknown"
            os.makedirs(PROMPTS, exist_ok=True)
            with open(os.path.join(PROMPTS, step + ".txt"), "w", encoding="utf-8") as handle:
                handle.write(text)
            if step == "implement":
                commit_greeting(cwd)
            body = f"Stub {step} done.\nOUTCOME: " + json.dumps({"ok": True, "summary": f"stub {step}"})
            send({"jsonrpc": "2.0", "method": "session/update", "params": {
                "sessionId": "stub-session",
                "update": {"sessionUpdate": "agent_message_chunk", "content": {"type": "text", "text": body}}}})
            send({"jsonrpc": "2.0", "id": ident, "result": {"stopReason": "end_turn"}})
        elif ident is not None:
            send({"jsonrpc": "2.0", "id": ident, "result": {}})


if __name__ == "__main__":
    main()
