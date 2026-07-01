#!/usr/bin/env python3
"""Live human-readable monitor for pi-garden's run.log.

The log is mixed content:
  - plain-text markers from run.sh (=== run ... ===, "collapse detected", etc.)
  - a JSON header line from pi's session manager
  - JSON event lines, one per line (--mode json stream)

This tails the file and renders each line: JSON events get pretty-printed with
color and truncated args/results; non-JSON lines pass through dimmed so you still
see run.sh's section markers in context.

Usage:
  python3 monitor.py              # tail run.log live
  python3 monitor.py -n 200       # start from last 200 lines, then live
  python3 monitor.py other.log    # watch a different file
  python3 monitor.py --no-color   # disable ANSI
"""
from __future__ import annotations
import argparse
import json
import subprocess
import sys
from typing import Any

# ANSI. Ponytail: hand-rolled, no dep. rich would be overkill for a tail pipe.
class C:
    RESET = "\033[0m"; DIM = "\033[2m"; BOLD = "\033[1m"
    RED = "\033[31m"; GREEN = "\033[32m"; YELLOW = "\033[33m"
    CYAN = "\033[36m"; MAGENTA = "\033[35m"; WHITE = "\033[37m"

def _short(s: Any, n: int = 200) -> str:
    s = str(s).strip().replace("\n", " ⏎ ")
    return s if len(s) <= n else s[:n - 1] + "…"

# Per-tool one-liner summaries — pull the most informative arg.
def arg_summary(tool: str, args: dict) -> str:
    if not isinstance(args, dict):
        return _short(args)
    if tool == "bash":
        return _short(args.get("command"), 160)
    for k in ("path", "file_path", "pattern"):
        if args.get(k):
            return f"{k}={_short(args[k], 100)}"
    if tool in {"grep", "ast_search"} and args.get("pattern"):
        return f"pattern={_short(args['pattern'], 100)}"
    # Fallback: show short keys, truncate values.
    parts = [f"{k}={_short(v, 60)}" for k, v in list(args.items())[:4]
             if isinstance(v, (str, int, bool))]
    return " ".join(parts)

def result_summary(result: Any) -> str:
    if isinstance(result, dict):
        content = result.get("content", result)
        if isinstance(content, list):
            texts = [b.get("text", "") for b in content
                     if isinstance(b, dict) and b.get("type") == "text"]
            return _short(" ".join(t for t in texts if t))
    return _short(result)

# Lifecycle markers we never want to see — pure noise between the signal.
_NOISE = {"session_start", "session_shutdown", "queue_update",
         "session_info_changed", "thinking_level_changed",
         "turn_start", "turn_end", "message_start",
         "message_update", "message_end"}  # streaming path extracts their content; remainder is noise

# Real run.log schema (from --mode json): message_update wraps assistantMessageEvent,
# whose `type` is text_delta/thinking_delta/toolcall_delta/..._start/..._end.
# assistantMessageEvent.partial.content[-1] is the CUMULATIVE live block.
# Thinking blocks use key "thinking"; text blocks use "text"; toolCall blocks we skip
# (we wait for tool_execution_start, which has parsed args).
_STREAMABLE = {"text_start", "text_delta", "text_end",
               "thinking_start", "thinking_delta", "thinking_end"}

def streaming_block(evt: dict) -> tuple[str, str] | None:
    """If evt is a streamable assistant text/thinking delta, return (kind, text).

    kind is 'text' or 'think'; text is the CUMULATIVE content of the live block.
    Returns None for toolcall deltas, lifecycle noise, non-assistant messages, or
    anything we render as a discrete line instead.
    """
    if evt.get("type") != "message_update":
        return None
    ame = evt.get("assistantMessageEvent")
    if not isinstance(ame, dict) or ame.get("type") not in _STREAMABLE:
        return None
    partial = ame.get("partial") or {}
    content = partial.get("content") or []
    if not content:
        return None
    last = content[-1]
    if not isinstance(last, dict):
        return None
    lt = last.get("type")
    if lt == "text" and last.get("text"):
        return ("text", last["text"])
    if lt == "thinking" and last.get("thinking"):
        return ("think", last["thinking"])
    return None

def render_event(evt: dict) -> str | None:
    """Render a NON-streaming event to a fixed line. Returns None to skip.

    Assistant text streaming is handled separately by the main loop (it needs
    line-overwrite state); this function only handles tool/lifecycle/error lines.
    """
    t = evt.get("type", "")

    if t == "tool_execution_start":
        return f"{C.CYAN}▶ {evt.get('toolName','?')}{C.RESET}  {C.DIM}{arg_summary(evt.get('toolName',''), evt.get('args',{}))}{C.RESET}"

    if t == "tool_execution_end":
        mark = f"{C.RED}✗" if evt.get("isError") else f"{C.GREEN}◀"
        tail = f"  {C.DIM}{result_summary(evt.get('result'))}{C.RESET}" if evt.get("result") else ""
        return f"{mark} {evt.get('toolName','?')}{C.RESET}{tail}"

    if t == "tool_execution_update":
        pr = evt.get("partialResult")
        if not pr:
            return None
        return f"{C.DIM}  … {evt.get('toolName','?')}: {result_summary(pr)}{C.RESET}"

    if t == "agent_start":
        return f"{C.YELLOW}{C.BOLD}── agent start ──{C.RESET}"
    if t == "agent_end":
        return f"{C.YELLOW}{C.BOLD}── agent end ──{C.RESET}"
    if t == "error":
        return f"{C.RED}!! {evt.get('message') or evt.get('error') or evt}{C.RESET}"
    if t == "compaction_start":
        return f"{C.YELLOW}[compact] {evt.get('reason','')}{C.RESET}"
    if t in _NOISE:
        return None
    if t:
        return f"{C.DIM}[{t}]{C.RESET}"
    return f"{C.DIM}{_short(evt, 120)}{C.RESET}"

def main() -> int:
    ap = argparse.ArgumentParser(description="Live monitor for pi-garden run.log")
    ap = argparse.ArgumentParser(description="Live monitor for pi-garden run.log")
    ap.add_argument("file", nargs="?", default="log/run.log")
    ap.add_argument("-n", "--from", dest="from_lines", type=int, default=20,
                    help="start from last N lines before tailing (0 = tail only)")
    ap.add_argument("--no-color", action="store_true")
    args = ap.parse_args()

    if args.no_color:
        # Neutralize the C class by reassigning its attrs is fiddly; cheap-out:
        for k in ("RESET","DIM","BOLD","RED","GREEN","YELLOW","CYAN","MAGENTA","WHITE"):
            setattr(C, k, "")

    cmd = ["tail", "-n", str(max(args.from_lines, 0)), "-f", args.file]
    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                text=True, bufsize=1)
    except FileNotFoundError:
        sys.exit("tail not found — this script needs a POSIX tail -f")
    # Streaming state. The model's text is multi-paragraph; \r line-overwrite
    # only works for a single physical line, so we commit COMPLETE lines (all
    # text up to the last \n) with real newlines and let them scroll naturally,
    # and \r-overwrite only the short in-progress tail. That keeps the live
    # overwrite to one line that won't wrap and stack.
    cur_kind = None       # 'text' | 'think' | None
    committed = ""        # cumulative complete-line prefix already flushed for this block
    pending = ""          # current in-progress (since-last-\n) text, shown via \r

    def _clear_line() -> None:
        sys.stdout.write("\r\033[K")
        sys.stdout.flush()

    def _show_pending(kind: str, text: str) -> None:
        """Overwrite the current line with a TRUNCATED in-progress tail."""
        _clear_line()
        color = C.WHITE if kind == "text" else C.MAGENTA
        prefix = "" if kind == "text" else "[think] "
        # Cap at terminal width so it never wraps (wrap breaks \r overwrite).
        import shutil; w = shutil.get_terminal_size().columns
        cap = max(20, w - len(prefix) - len(C.RESET) - 1)
        show = text if len(text) <= cap else "…" + text[(-(cap - 1)):]
        show = show.replace("\n", " ⏎ ")
        sys.stdout.write(f"{color}{prefix}{show}{C.RESET}")
        sys.stdout.flush()

    def flush_stream() -> None:
        """Finalize: commit any in-progress tail as a real line, reset state."""
        nonlocal cur_kind, committed, pending
        if cur_kind is None:
            return
        if pending:
            _clear_line()
            color = C.WHITE if cur_kind == "text" else C.MAGENTA
            prefix = "" if cur_kind == "text" else "[think] "
            sys.stdout.write(f"{color}{prefix}{_short(pending, 600)}{C.RESET}\n")
            sys.stdout.flush()
        cur_kind, committed, pending = None, "", ""

    try:
        assert proc.stdout is not None
        for line in proc.stdout:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            try:
                evt = json.loads(line)
            except json.JSONDecodeError:
                # Plain text from run.sh itself — never part of a stream.
                flush_stream()
                print(f"{C.DIM}{line}{C.RESET}", flush=True)
                continue

            # Is this an assistant text/thinking delta we can stream-merge?
            block = streaming_block(evt)
            if block:
                kind, text = block
                # New block / kind change → start fresh.
                if kind != cur_kind:
                    flush_stream()
                    cur_kind, committed, pending = kind, "", ""
                # Commit any newly-complete lines (up to last \n) as real output.
                last_nl = text.rfind("\n")
                if last_nl >= 0:
                    fresh_complete = text[:last_nl + 1]
                    if len(fresh_complete) > len(committed):
                        _clear_line()  # wipe the in-progress overwrite first
                        new_lines = fresh_complete[len(committed):]
                        color = C.WHITE if kind == "text" else C.MAGENTA
                        prefix = "" if kind == "text" else "[think] "
                        # Indent continuation so committed stream lines read as a block.
                        pad = "" if kind == "text" else "  "
                        sys.stdout.write(f"{color}{prefix}"
                                         f"{new_lines.rstrip(chr(10))}{C.RESET}\n")
                        sys.stdout.flush()
                        committed = fresh_complete
                # Show the in-progress tail via overwrite.
                pending = text[last_nl + 1:] if last_nl >= 0 else text
                _show_pending(kind, pending)
                continue

            # Non-streaming event. Finalize any in-progress line first.
            flush_stream()
            rendered = render_event(evt)
            if rendered is not None:
                print(rendered, flush=True)
    except KeyboardInterrupt:
        flush_stream()
        print(f"{C.DIM}-- stopped --{C.RESET}")
    finally:
        proc.terminate()
        proc.wait(timeout=2)
    return 0

if __name__ == "__main__":
    sys.exit(main())
