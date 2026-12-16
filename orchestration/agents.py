"""Read-only detection of running agent processes and use of the local registry.

See spec/acpgen.spec (Part A) section 6. This module never signals,
kills, or modifies a detected process: it must not import `signal` or call
`os.kill`. The only writes go to the console's own sqlite registry through
`Store.write()`. Control of agents is gated by `require_managed`, which refuses
any agent the console did not start.
"""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess

from .acp import AcpClient, AcpTransport
from .state import WorkflowError, now
from .transcripts import SAFE_COMPONENT

# Ordered signature table: first match wins. Matched against the full command
# line (or the image path when argv is unavailable, e.g. `ps -W` fallback).
SIGNATURES = [
    ("codex-app-server", re.compile(r"app-server-daemon|app-server.*--stdio|--stdio.*app-server|codex(\.exe)?\s+app-server", re.I)),
    ("codex-acp", re.compile(r"codex-acp", re.I)),
    ("vibe-acp", re.compile(r"vibe-acp(\.exe)?", re.I)),
    ("agy-acp", re.compile(r"[/\\]agy(\.exe)?\s+acp(\s|$)", re.I)),
    ("acp-runtime", re.compile(r"acp-agents", re.I)),
    ("codex-cli", re.compile(r"[/\\]codex(\.exe)?([\s]|$)", re.I)),
    ("claude", re.compile(r"[/\\]claude(\.exe)?([\s]|$)", re.I)),
]

SECRET_FLAG = re.compile(r"(--?[A-Za-z0-9_]*(?:password|passwd|secret|token|api[-_]?key|authorization)[A-Za-z0-9_-]*\s*)(\S+)", re.I)
PS_LINE = re.compile(r"^\s*(\d+)\s+(\d+)\s+\d+\s+\d+\s+\S+\s+\d+\s+\S+\s+(.*)$")
CIM_COMMAND = (
    "Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,CommandLine,CreationDate "
    "| ConvertTo-Json -Compress"
)


def mask_command(command: str) -> str:
    """Mask values of secret-looking flags before persisting an argv."""
    return SECRET_FLAG.sub(lambda match: match.group(1) + "***", command or "")


def classify(command):
    """Return the agent kind for a command line, or None."""
    if not command:
        return None
    for kind, pattern in SIGNATURES:
        if pattern.search(command):
            return kind
    return None


def parse_ps_w(text):
    """Parse `ps -W` output. On Windows the COMMAND column is the image path only."""
    processes = []
    for line in text.splitlines():
        match = PS_LINE.match(line)
        if match:
            processes.append({
                "pid": int(match.group(1)), "ppid": int(match.group(2)),
                "command": match.group(3).strip(), "started": None,
            })
    return processes


def _cim_datetime(value):
    """Convert a WMI datetime (YYYYMMDDHHMMSS.ffffff+UUU) or ISO string, best effort."""
    if not value:
        return None
    value = str(value)
    if re.match(r"^\d{14}\.\d+[+-]\d{3}$", value):
        try:
            stamp = datetime.strptime(value[:14], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            return stamp.isoformat(timespec="seconds")
        except ValueError:
            return None
    try:
        return datetime.fromisoformat(value).isoformat(timespec="seconds")
    except ValueError:
        return None


def parse_cim_json(text):
    """Parse PowerShell `Get-CimInstance Win32_Process | ConvertTo-Json` output."""
    data = json.loads(text) if text.strip() else []
    if isinstance(data, dict):
        data = [data]
    processes = []
    for row in data:
        try:
            pid = int(row.get("ProcessId") or 0)
        except (TypeError, ValueError):
            continue
        if pid:
            processes.append({
                "pid": pid,
                "ppid": int(row.get("ParentProcessId") or 0),
                "command": (row.get("CommandLine") or "").strip(),
                "started": _cim_datetime(row.get("CreationDate")),
            })
    return processes


def _iter_proc():
    processes = []
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit():
            continue
        try:
            command = (entry / "cmdline").read_bytes().replace(b"\0", b" ").decode("utf-8", "replace").strip()
            ppid = None
            stat = (entry / "stat").read_text(encoding="utf-8", errors="replace")
            rest = stat.rsplit(")", 1)[1].split()
            if len(rest) > 1:
                ppid = int(rest[1])
        except (OSError, ValueError, IndexError):
            continue
        if command:
            processes.append({"pid": int(entry.name), "ppid": ppid, "command": command, "started": None})
    return processes


def iter_processes():
    """Live process list as {pid, ppid, command, started} dicts."""
    if os.name == "nt":
        powershell = shutil.which("powershell") or shutil.which("powershell.exe")
        if powershell:
            try:
                result = subprocess.run(
                    [powershell, "-NoProfile", "-NonInteractive", "-Command", CIM_COMMAND],
                    capture_output=True, text=True, encoding="utf-8", errors="replace",
                    timeout=60, check=False,
                )
                if result.returncode == 0 and result.stdout.strip():
                    return parse_cim_json(result.stdout)
            except (OSError, subprocess.SubprocessError, ValueError):
                pass  # Fall back to `ps -W` (image path only).
        result = subprocess.run(["ps", "-W"], capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=30, check=False)
        return parse_ps_w(result.stdout)
    return _iter_proc()


def default_home():
    """Home root for read-only cross-references: ACP_AGENT_HOME override, else Path.home()."""
    return Path(os.environ.get("ACP_AGENT_HOME") or Path.home())


def known_endpoints(home=None):
    """Read-only cross-reference of known ACP control endpoints, if present."""
    home = Path(home) if home is not None else default_home()
    endpoints = []
    control = home / ".codex" / "app-server-control"
    if control.is_dir():
        for entry in sorted(control.iterdir()):
            if entry.is_file():
                endpoints.append(str(entry))
    index = home / ".codex" / "session_index.jsonl"
    threads = []
    if index.is_file():
        for line in index.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                row = json.loads(line)
                if isinstance(row, dict) and row.get("id"):
                    threads.append({"id": row["id"], "thread_name": row.get("thread_name", "")})
            except ValueError:
                continue
    return {"control_files": endpoints, "codex_threads": threads}


def scan_procs(scan):
    """Resolve a scan argument: None -> live iter_processes(), callable -> call it, else iterable."""
    if scan is None:
        return iter_processes()
    return scan() if callable(scan) else scan


def detect_agents(store, scan=None, home=None):
    """Scan processes, refresh the registry, and return the detection report.

    Read-only with respect to detected processes; the only writes are registry
    upserts through Store.write().
    """
    processes = scan_procs(scan)
    detected = []
    for proc in processes:
        kind = classify(proc.get("command"))
        if kind:
            detected.append({**proc, "kind": kind})
    detected.sort(key=lambda proc: proc["pid"])
    seen = {proc["pid"] for proc in detected}
    with store.write():
        new = 0
        for proc in detected:
            _, created = store.upsert_agent(
                id=None, kind=proc["kind"], pid=proc["pid"], ppid=proc.get("ppid"),
                command=mask_command(proc.get("command", "")), started=proc.get("started"),
                managed=0, source="process-scan",
            )
            new += created
        gone = store.clear_unseen_agents(seen)
        agents = [dict(row) for row in store.list_agents()]
    return {
        "agents": agents, "detected": len(detected), "new": new, "gone": gone,
        "known_endpoints": known_endpoints(home),
    }


def list_agents(store, scan=None):
    """Merge the registry with a live scan in memory. Performs no writes."""
    live = {}
    for proc in scan_procs(scan):
        if classify(proc.get("command")):
            live[proc["pid"]] = proc
    rows = [dict(row) for row in store.list_agents()]
    merged = []
    for pid, proc in sorted(live.items()):
        row = next((r for r in rows if r["pid"] == pid), None)
        merged.append({
            "id": row["id"] if row else f"live-{pid}",
            "kind": classify(proc["command"]) or (row["kind"] if row else "unknown"),
            "pid": pid, "ppid": proc.get("ppid"),
            "command": row["command"] if row else mask_command(proc.get("command", "")),
            "started": proc.get("started") or (row["started"] if row else None),
            "managed": row["managed"] if row else 0,
            "source": row["source"] if row else "process-scan",
            "last_seen": row["last_seen"] if row else now(),
            "running": 1,
        })
    for row in rows:
        if row["pid"] is None or row["pid"] not in live:
            merged.append({**row, "running": 0})
    merged.sort(key=lambda row: (row["managed"], row["last_seen"], row["id"]), reverse=True)
    return merged


def subtree_lines(processes, root_pid, max_depth=3):
    """Depth-limited (<= max_depth), cycle-safe descendant tree of root_pid (spec §16.9.1).

    Pure: takes the live process list, returns indented ASCII lines with masked
    commands. Performs no registry writes.
    """
    children = {}
    for proc in processes:
        children.setdefault(proc.get("ppid"), []).append(proc)
    lines = []

    def visit(pid, depth, seen):
        if depth >= max_depth or pid in seen:
            return
        seen.add(pid)
        for child in sorted(children.get(pid, []), key=lambda p: p["pid"]):
            if child["pid"] in seen:
                continue  # cycle-safe
            lines.append(("  " * depth) + f"pid {child['pid']}  {mask_command(child.get('command', ''))}")
            visit(child["pid"], depth + 1, seen)

    visit(root_pid, 0, set())
    return lines


def parent_chain_lines(processes, root_pid):
    """Ancestors of root_pid up to the first process outside the agent signatures (spec §16.9.1)."""
    by_pid = {proc["pid"]: proc for proc in processes}
    chain = []
    proc = by_pid.get(root_pid)
    seen = {root_pid}
    while proc is not None and proc.get("ppid") in by_pid and proc["ppid"] not in seen:
        parent = by_pid[proc["ppid"]]
        if not classify(parent.get("command")):
            break
        chain.append(f"pid {parent['pid']}  {mask_command(parent.get('command', ''))}")
        seen.add(parent["ppid"])
        proc = parent
    return chain


def prune_agents(store, scan=None):
    """Mark unseen pids as gone, delete dead rows, and return the prune report.

    Read-only with respect to detected processes; the only writes are registry
    deletions through Store.write(). v1.7 (operator decision D3): also reclaims
    sandboxes rows whose worktree no longer exists on disk.
    """
    processes = scan_procs(scan)
    seen = {proc["pid"] for proc in processes if classify(proc.get("command"))}
    with store.write():
        gone = store.clear_unseen_agents(seen)
        pruned = store.prune_dead_agents()
        sandboxes_pruned = 0
        for sandbox in store.list_sandboxes():
            path = Path(sandbox["path"])
            if not path.is_dir() or path.is_symlink():
                store.db.execute("DELETE FROM sandboxes WHERE name = ?", (sandbox["name"],))
                sandboxes_pruned += 1
        agents = [dict(row) for row in store.list_agents()]
    return {"agents": agents, "gone": gone, "pruned": pruned,
            "sandboxes_pruned": sandboxes_pruned}


def require_managed(store, agent_id):
    """Guardrail seam: return the agent row only if the console started it."""
    row = store.get_agent(agent_id)
    if row is None:
        raise WorkflowError(f"Unknown agent {agent_id}.")
    if not row["managed"]:
        raise WorkflowError(
            f"Refusing to control agent {agent_id}: it was not started by this console."
        )
    return row


# --- L4b: ACP server discovery (read-only allowlist) and heartbeat ---

SERVERS_FILE = "acp-servers.json"
DISCOVER_METHODS = ("initialize", "thread/list", "session/list")  # + "initialized"; never turn/* or session/cancel


def load_servers(directory: Path, extra_commands=()):
    """ACP server configs: .acp-orchestrator/acp-servers.json (0600) + --command NAME=ARGV... overrides.

    Servers are only ever spawned from this configuration, never connected to
    via the endpoint/control files of detected agents.
    """
    path = directory / SERVERS_FILE
    servers = {}
    if path.is_file():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as exc:
            raise WorkflowError(f"Invalid {SERVERS_FILE}: {exc}") from exc
        if isinstance(data, dict):
            servers = {
                str(name): [str(arg) for arg in argv]
                for name, argv in data.items() if isinstance(argv, list) and argv
            }
    else:
        # §16.11 (v1.11): the configured server set is the Vibe ACP server only.
        vibe = shutil.which("vibe-acp.exe" if os.name == "nt" else "vibe-acp") or shutil.which("vibe-acp")
        if vibe:
            servers["vibe"] = [vibe]
        try:
            path.write_text(json.dumps(servers) + "\n", encoding="utf-8")
            os.chmod(path, 0o600)
        except OSError:
            pass
    for item in extra_commands or ():
        name, sep, argv = item.partition("=")
        if not sep or not SAFE_COMPONENT.match(name) or not argv.strip():
            raise WorkflowError(f"--command must be NAME=ARGV, got {item!r}.")
        servers[name] = split_argv(argv)
    return servers


def split_argv(argv: str):
    """Split a command line without mangling Windows backslash paths.

    shlex in posix mode would eat backslashes; posix=False keeps them but
    leaves the quotes that shlex.join added, so strip one layer of matching
    quotes from each token.
    """
    tokens = shlex.split(argv, posix=False)
    return [
        token[1:-1] if len(token) >= 2 and token[0] == token[-1] and token[0] in "'\"" else token
        for token in tokens
    ]


def heartbeat_managed(store, scan=None):
    """Refresh last_seen only for managed rows whose pid is alive with a matching cmdline."""
    live = {proc["pid"]: proc for proc in scan_procs(scan) if classify(proc.get("command"))}
    refreshed = 0
    with store.write():
        for row in store.list_agents():
            if not row["managed"] or row["pid"] is None:
                continue
            proc = live.get(row["pid"])
            if (
                proc is not None
                and classify(proc.get("command")) == row["kind"]
                and mask_command(proc.get("command", "")) == row["command"]
            ):
                store.db.execute(
                    "UPDATE agents SET last_seen = ? WHERE id = ?", (now(), row["id"])
                )
                refreshed += 1
    return refreshed


def discover_agents(store, scan=None, extra_commands=None):
    """Spawn each configured ACP server and call thread/list (read-only allowlist).

    Only initialize + the initialized notification + thread/list are ever sent;
    AcpClient.allowed_methods enforces this structurally. Per-server failures
    are reported as ok:false, not exit 1. Also refreshes the heartbeat of live
    managed registry rows.
    """
    servers = load_servers(store.directory, extra_commands)
    workspace = store.directory.parent
    results = []
    for name in sorted(servers):
        entry = {"name": name, "ok": False, "threads": []}
        try:
            with AcpTransport(workspace, servers[name], server_name=name) as transport:
                client = AcpClient(transport, allowed_methods=set(DISCOVER_METHODS))
                client.request("initialize", {"clientInfo": {"name": "acp_orchestrator", "version": "1.0.0"}}, timeout=15)
                client.notify("initialized")
                try:
                    threads = client.request("thread/list", {}, timeout=15)
                    entry["threads"] = threads.get("threads", []) if isinstance(threads, dict) else []
                except WorkflowError:
                    # Standard ACP servers (vibe-acp) have no thread/list: fall back to session/list.
                    sessions = client.request("session/list", {"cwd": str(workspace)}, timeout=15)
                    raw = sessions.get("sessions", []) if isinstance(sessions, dict) else []
                    entry["threads"] = [
                        {"id": s.get("sessionId"), "name": s.get("cwd", "")} for s in raw if isinstance(s, dict)
                    ]
                entry["ok"] = True
        except (WorkflowError, OSError, KeyError, ValueError) as exc:
            entry["error"] = str(exc)
        results.append(entry)
    heartbeat_managed(store, scan)
    return {"servers": results, "agents": list_agents(store, scan)}


def format_agent(row) -> str:
    pid = str(row["pid"]) if row["pid"] is not None else "-"
    managed = "managed" if row["managed"] else "external"
    started = row.get("started") or "-"
    command = row.get("command") or "-"
    if len(command) > 60:
        command = "..." + command[-57:]
    state = "running" if row.get("running", 1) else "not running"
    return (
        f"{row['id'][:12]}  {row['kind']:<18} {pid:>7}  {managed:<8} "
        f"{row['source']:<13} {row['last_seen']}  {state:<12} {started}  {command}"
    )
