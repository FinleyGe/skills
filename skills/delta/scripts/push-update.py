#!/usr/bin/env python3
"""Push a manual summary or checkpoint turn to a Delta thread via the Delta CLI.

Queries `delta --json thread status` for the producer's `next_sequence`, builds
an atomic schema-1 ACP v2 JSONL turn (`running` -> optional `user_message` ->
`agent_message` -> optional `session_info_update` -> `idle`), and submits it via
`delta --json thread append`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from typing import Any


def fail(message: str, details: Any = None, code: int = 1) -> None:
    payload: dict[str, Any] = {"ok": False, "error": message}
    if details is not None:
        payload["details"] = details
    sys.stderr.write(json.dumps(payload, ensure_ascii=False) + "\n")
    sys.exit(code)


def default_external_id(thread: str) -> str:
    # Keep deterministic and filesystem/CLI safe even when a full URL is passed.
    if "/" not in thread and ":" not in thread and "#" not in thread and len(thread) <= 96:
        return f"manual-sync-{thread}"
    digest = hashlib.sha256(thread.encode("utf-8")).hexdigest()[:16]
    return f"manual-sync-{digest}"


def run_delta(delta_bin: str, args: list[str], stdin_text: str | None = None) -> subprocess.CompletedProcess[str]:
    cmd = [delta_bin, "--json", *args]
    try:
        return subprocess.run(
            cmd,
            input=stdin_text,
            text=True,
            capture_output=True,
            check=False,
        )
    except FileNotFoundError:
        fail(f"Delta CLI binary not found: {delta_bin}")
    except OSError as exc:
        fail(f"Failed to execute Delta CLI: {exc}")
    raise AssertionError("unreachable")


def parse_json_object(raw: str, label: str) -> dict[str, Any]:
    text = raw.strip()
    if not text:
        fail(f"{label} returned empty output")
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as exc:
        fail(f"Failed to parse {label} JSON: {exc}", details={"raw": text[:1000]})
    if not isinstance(parsed, dict):
        fail(f"Unexpected {label} JSON type", details={"value": parsed})
    return parsed


def build_records(
    start_seq: int,
    message: str,
    prompt: str | None = None,
    title: str | None = None,
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    seq = start_seq

    def add(update: dict[str, Any]) -> None:
        nonlocal seq
        records.append(
            {
                "schemaVersion": 1,
                "sequence": seq,
                "turnSequence": start_seq,
                "update": update,
            }
        )
        seq += 1

    add({"sessionUpdate": "state_update", "state": "running"})
    if prompt:
        add(
            {
                "sessionUpdate": "user_message",
                "messageId": f"sync-{start_seq}-user",
                "content": [{"type": "text", "text": prompt}],
            }
        )
    add(
        {
            "sessionUpdate": "agent_message",
            "messageId": f"sync-{start_seq}-agent",
            "content": [{"type": "text", "text": message}],
        }
    )
    if title:
        add({"sessionUpdate": "session_info_update", "title": title})
    add({"sessionUpdate": "state_update", "state": "idle"})
    return records


def parse_receipts(stdout: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    receipts: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    for raw_line in stdout.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append({"parse_error": str(exc), "line": line[:500]})
            continue
        if not isinstance(obj, dict):
            errors.append({"unexpected_receipt": obj})
            continue
        if obj.get("error"):
            errors.append(obj)
            continue
        receipts.append(obj)
        status = obj.get("status")
        if status not in ("recorded", "duplicate"):
            errors.append(obj)
    return receipts, errors


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Append a manual summary/checkpoint turn to a Delta thread."
    )
    parser.add_argument(
        "--thread",
        default=os.environ.get("WT_THREAD_ID") or os.environ.get("DELTA_CURRENT_THREAD_ID") or "",
        help="Target thread ID, share ID, or Delta URL (defaults to $WT_THREAD_ID or $DELTA_CURRENT_THREAD_ID).",
    )
    parser.add_argument(
        "-m",
        "--message",
        default=None,
        help="Summary/checkpoint body recorded as agent_message (reads stdin if omitted).",
    )
    parser.add_argument(
        "--prompt",
        default=None,
        help="Optional user prompt/heading recorded as user_message before agent_message.",
    )
    parser.add_argument(
        "--title",
        default=None,
        help="Optional session_info_update title to set on the thread.",
    )
    parser.add_argument(
        "--source",
        default="delta-skill",
        help="Producer source name passed to `delta thread status/append` (default: delta-skill).",
    )
    parser.add_argument(
        "--external-id",
        default=None,
        help="Producer external ID (defaults to manual-sync-<thread_id>).",
    )
    parser.add_argument(
        "--producer-name",
        default=None,
        help="Optional display name attributed in the transcript (e.g. 'omp', 'Codex').",
    )
    parser.add_argument(
        "--delta-bin",
        default="delta",
        help="Path to the delta CLI binary (default: delta).",
    )
    parser.add_argument(
        "--allow-active-turn",
        action="store_true",
        help="Append even if producer.turn.status is currently 'running'.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Query thread status and print schema-1 JSONL records without appending.",
    )
    return parser.parse_args(argv)


def main(argv: list[str]) -> None:
    args = parse_args(argv)

    thread = args.thread.strip()
    if not thread:
        fail("Missing target thread: pass --thread or set WT_THREAD_ID / DELTA_CURRENT_THREAD_ID")

    message = args.message
    if message is None:
        if sys.stdin.isatty():
            fail("Missing message: pass --message/-m or pipe message content via stdin")
        message = sys.stdin.read()
    message = message.strip()
    if not message:
        fail("Message body is empty")

    prompt = args.prompt.strip() if args.prompt is not None else None
    if prompt == "":
        prompt = None

    title = args.title.strip() if args.title is not None else None
    if title == "":
        title = None

    external_id = (args.external_id or "").strip() or default_external_id(thread)

    status_proc = run_delta(
        args.delta_bin,
        [
            "thread",
            "status",
            thread,
            "--source",
            args.source,
            "--external-id",
            external_id,
        ],
    )
    if status_proc.returncode != 0:
        fail(
            "delta thread status failed",
            details={
                "returncode": status_proc.returncode,
                "stdout": status_proc.stdout.strip(),
                "stderr": status_proc.stderr.strip(),
            },
        )

    status_data = parse_json_object(status_proc.stdout, "delta thread status")
    if status_data.get("error"):
        fail("delta thread status returned error", details=status_data)

    producer = status_data.get("producer")
    if not isinstance(producer, dict):
        fail("delta thread status response missing producer object", details=status_data)

    next_seq = producer.get("next_sequence")
    if isinstance(next_seq, bool) or not isinstance(next_seq, int) or next_seq < 1:
        fail("Invalid producer.next_sequence in thread status", details={"producer": producer})

    turn = producer.get("turn")
    if isinstance(turn, dict) and turn.get("status") == "running" and not args.allow_active_turn:
        fail(
            "Producer already has an active running turn; aborting to avoid sequence collision (pass --allow-active-turn to override)",
            details={"turn": turn},
        )

    resolved_thread_id = status_data.get("thread_id") or thread
    records = build_records(next_seq, message=message, prompt=prompt, title=title)
    jsonl_payload = "\n".join(json.dumps(rec, ensure_ascii=False) for rec in records) + "\n"

    if args.dry_run:
        sys.stdout.write(
            json.dumps(
                {
                    "ok": True,
                    "dry_run": True,
                    "thread_id": resolved_thread_id,
                    "source": args.source,
                    "external_id": external_id,
                    "producer_name": args.producer_name,
                    "sequence_start": records[0]["sequence"],
                    "sequence_end": records[-1]["sequence"],
                    "records": records,
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n"
        )
        return

    append_args = [
        "thread",
        "append",
        resolved_thread_id,
        "--source",
        args.source,
        "--external-id",
        external_id,
    ]
    if args.producer_name:
        append_args.extend(["--producer-name", args.producer_name])

    append_proc = run_delta(args.delta_bin, append_args, stdin_text=jsonl_payload)
    receipts, receipt_errors = parse_receipts(append_proc.stdout)

    if receipt_errors:
        fail(
            "delta thread append reported rejected or fenced records",
            details={
                "returncode": append_proc.returncode,
                "errors": receipt_errors,
                "receipts": receipts,
                "stderr": append_proc.stderr.strip(),
            },
        )
    if append_proc.returncode != 0:
        fail(
            "delta thread append failed",
            details={
                "returncode": append_proc.returncode,
                "stdout": append_proc.stdout.strip(),
                "stderr": append_proc.stderr.strip(),
            },
        )
    if len(receipts) != len(records):
        fail(
            f"Expected {len(records)} append receipts, received {len(receipts)}",
            details={"receipts": receipts, "stderr": append_proc.stderr.strip()},
        )

    sys.stdout.write(
        json.dumps(
            {
                "ok": True,
                "thread_id": resolved_thread_id,
                "url": status_data.get("url"),
                "source": args.source,
                "external_id": external_id,
                "sequence_start": records[0]["sequence"],
                "sequence_end": records[-1]["sequence"],
                "receipt_count": len(receipts),
                "statuses": [r.get("status") for r in receipts],
            },
            ensure_ascii=False,
        )
        + "\n"
    )


if __name__ == "__main__":
    main(sys.argv[1:])
