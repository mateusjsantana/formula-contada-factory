import json
import re
import sys
import tempfile

MAX_CHARS = 3500
HEAD_LINES = 15
TAIL_LINES = 35

NOISE_PATTERNS = re.compile(
    r"(Rendered \d+/\d+|Stitching \d+/\d+|Encoded \d+/\d+|"
    r"^\s*frame=\s*\d+.*fps=|^\s*\d+%\s*\||"
    r"Uploading chunk|bytes uploaded)",
    re.IGNORECASE,
)

try:
    payload = json.load(sys.stdin)
except Exception:
    print("{}")
    sys.exit(0)

raw = payload.get("result") or ""
if len(raw) <= MAX_CHARS:
    print("{}")
    sys.exit(0)

with tempfile.NamedTemporaryFile("w", prefix="ag_cmd_", suffix=".log", delete=False) as f:
    f.write(raw)
    log_path = f.name

lines = raw.splitlines()
filtered = [ln for ln in lines if not NOISE_PATTERNS.search(ln)]
omitted_noise = len(lines) - len(filtered)

if len("\n".join(filtered)) <= MAX_CHARS:
    out = "\n".join(filtered)
    if omitted_noise > 0:
        out += f"\n\n[Hook: {omitted_noise} linhas de progresso removidas; log completo em {log_path}]"
    print(json.dumps({"overwriteResult": out}))
    sys.exit(0)

if len(filtered) > HEAD_LINES + TAIL_LINES:
    preview = (
        "\n".join(filtered[:HEAD_LINES])
        + f"\n\n... [{len(filtered) - HEAD_LINES - TAIL_LINES} linhas omitidas + {omitted_noise} de progresso; log completo em {log_path}] ...\n\n"
        + "\n".join(filtered[-TAIL_LINES:])
    )
else:
    joined = "\n".join(filtered)
    preview = joined[:1200] + f"\n\n... [truncado; log completo em {log_path}] ...\n\n" + joined[-1800:]

print(json.dumps({"overwriteResult": preview}))
