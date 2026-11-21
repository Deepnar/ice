"""Z4's token recorder: a pass-through in front of Ollama that writes one line per request.

Every Z4 search stage starts one on its own port and points its system at it (lsrep.py reads
Z4_OLLAMA), so Mem0, A-Mem and Graphiti are measured the same way without touching their code, and a
stage's lines are its own even when several lanes share the server. Bodies pass through unchanged,
streamed as they arrive; only the request's model and the reply's token counts are read:

    native  /api/chat, /api/generate, /api/embed   prompt_eval_count, eval_count (a stream's last line)
    OpenAI  /v1/chat/completions, /v1/embeddings   usage.prompt_tokens, usage.completion_tokens

A client that hangs up mid-reply (A-Mem's 180 s timeout) closes the upstream request too, so Ollama
stops generating; its line says client_closed. Decided 2026-11-21 (maintainer): Z4 only, never LoCoMo.

    python experiments/z4/token_recorder.py --out <stage>.tokens.jsonl   # prints its port, then serves
"""

from __future__ import annotations

import argparse
import http.client
import json
import select
import socket
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

UPSTREAM = "http://127.0.0.1:11434"
KEEP = 4 << 20                      # bytes of a reply kept to read its counts (a stream keeps its tail)
DROP = {"host", "content-length", "transfer-encoding", "connection", "accept-encoding", "keep-alive"}


def counts(path, body):
    """(prompt_tokens, output_tokens) from a reply body, or (None, None)."""
    text = body.decode("utf-8", errors="replace").strip()
    candidates = []
    for line in reversed(text.splitlines()):          # a stream's counts sit on its last data line
        line = line.strip()
        if line.startswith("data:"):
            line = line[5:].strip()
        if line.startswith("{"):
            candidates.append(line)
            if len(candidates) > 3:
                break
    if text.startswith("{") and text not in candidates:
        candidates.insert(0, text)
    for raw in candidates:
        try:
            obj = json.loads(raw)
        except ValueError:
            continue
        usage = obj.get("usage") if isinstance(obj, dict) else None
        if isinstance(usage, dict) and "prompt_tokens" in usage:
            return usage.get("prompt_tokens"), usage.get("completion_tokens", 0)
        if isinstance(obj, dict) and "prompt_eval_count" in obj:
            return obj.get("prompt_eval_count"), obj.get("eval_count", 0)
    return None, None


class Recorder:
    def __init__(self, out, upstream=UPSTREAM):
        self.out, self.lock = out, threading.Lock()
        u = urlsplit(upstream)
        self.host, self.port = u.hostname, u.port or 80

    def write(self, row):
        with self.lock, open(self.out, "a") as f:
            f.write(json.dumps(row) + "\n")


def handler(rec):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *args):          # the stage log stays the system's own
            return None

        def forward(self):
            started = time.time()
            length = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(length) if length else b""
            try:
                model = json.loads(body).get("model") if body[:1] == b"{" else None
            except ValueError:
                model = None
            headers = {k: v for k, v in self.headers.items() if k.lower() not in DROP}
            row = dict(at=round(started, 3), method=self.command, path=self.path.split("?")[0], model=model)
            up = http.client.HTTPConnection(rec.host, rec.port, timeout=None)
            done, gone = threading.Event(), threading.Event()

            def watch():
                # A client that hangs up while Ollama is still generating (A-Mem's timeout on a reply
                # that never ends) must stop the generation, as it would without the recorder: Ollama
                # cancels when ITS client — this recorder — goes. Found 2026-11-22 testing: without
                # this, a non-streamed runaway reply kept generating after the caller had gone.
                while not done.is_set():
                    if select.select([self.connection], [], [], 0.5)[0]:
                        try:
                            data = self.connection.recv(1, socket.MSG_PEEK)
                        except OSError:
                            data = b""
                        if not data:
                            gone.set()
                            try:
                                up.sock.shutdown(socket.SHUT_RDWR)
                            except (OSError, AttributeError):
                                pass
                        return
            try:
                up.request(self.command, self.path, body=body or None, headers=headers)
                threading.Thread(target=watch, daemon=True).start()
                reply = up.getresponse()
                kept, chunked = bytearray(), reply.getheader("Content-Length") is None
                self.send_response(reply.status)
                for k, v in reply.getheaders():
                    if k.lower() not in DROP:
                        self.send_header(k, v)
                if chunked:
                    self.send_header("Transfer-Encoding", "chunked")
                else:
                    self.send_header("Content-Length", reply.getheader("Content-Length"))
                self.end_headers()
                status = reply.status
                try:
                    while True:
                        part = reply.read1(65536) if chunked else reply.read(65536)
                        if not part:
                            break
                        kept += part
                        if len(kept) > KEEP:
                            del kept[:len(kept) - KEEP]
                        if chunked:
                            self.wfile.write(f"{len(part):x}\r\n".encode() + part + b"\r\n")
                        else:
                            self.wfile.write(part)
                        self.wfile.flush()
                    if chunked:
                        self.wfile.write(b"0\r\n\r\n")
                        self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    status = "client_closed"            # the client gave up: stop Ollama too
                    self.close_connection = True
                prompt, output = counts(row["path"], bytes(kept))
                row.update(status=status, seconds=round(time.time() - started, 3),
                           prompt_tokens=prompt, output_tokens=output)
            except (OSError, http.client.HTTPException) as exc:
                if gone.is_set():
                    row.update(status="client_closed", seconds=round(time.time() - started, 3),
                               prompt_tokens=None, output_tokens=None)
                    self.close_connection = True
                else:
                    row.update(status="upstream_error", seconds=round(time.time() - started, 3),
                               error=str(exc)[:200])
                    try:
                        self.send_error(502, "recorder: Ollama unreachable")
                    except OSError:
                        pass
            finally:
                done.set()
                up.close()
                rec.write(row)

        do_GET = do_POST = do_HEAD = do_DELETE = forward

    return Handler


def serve(out, port=0, upstream=UPSTREAM):
    """Start serving on 127.0.0.1:*port* (0 = any free one) in a thread; returns the server."""
    server = ThreadingHTTPServer(("127.0.0.1", port), handler(Recorder(out, upstream)))
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", required=True)
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--upstream", default=UPSTREAM)
    args = parser.parse_args()
    server = serve(args.out, args.port, args.upstream)
    print(server.server_address[1], flush=True)       # the runner reads the port from this line
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        pass
    server.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


def summary(lines, out):
    """One stage's totals from its recorder lines: generation and embedding calls apart."""
    rows = [json.loads(line) for line in open(lines)] if lines.exists() else []
    gen = [r for r in rows if r["path"] in ("/api/chat", "/api/generate", "/v1/chat/completions")]
    emb = [r for r in rows if r["path"] in ("/api/embed", "/api/embeddings", "/v1/embeddings")]
    total = lambda rs, k: sum(r.get(k) or 0 for r in rs)
    result = dict(requests=len(rows), generate=dict(calls=len(gen), prompt_tokens=total(gen, "prompt_tokens"),
                                                    output_tokens=total(gen, "output_tokens"),
                                                    seconds=round(total(gen, "seconds"), 1)),
                  embed=dict(calls=len(emb), prompt_tokens=total(emb, "prompt_tokens")),
                  client_closed=sum(r.get("status") == "client_closed" for r in rows),
                  errors=sum(r.get("status") not in (200, "client_closed") for r in rows),
                  uncounted=sum(r.get("status") == 200 and r.get("prompt_tokens") is None for r in gen + emb),
                  lines=lines.name)
    out.write_text(json.dumps(result, indent=1) + "\n")
    return result
