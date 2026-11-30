"""Settings. Keys come from the Git-ignored .env file; nothing secret lives in code."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROMPTS = Path(__file__).parent / "prompts"
# On Vercel only /tmp can be written to, and it is emptied whenever the server restarts.
HOSTED = bool(os.getenv("VERCEL"))
CACHE_DIR = Path("/tmp/citescout-cache") if HOSTED else ROOT / ".cache"
RUNS_DIR = Path("/tmp/citescout-runs") if HOSTED else ROOT / "runs"
SAMPLES_DIR = ROOT / "samples" / "runs"  # example runs shipped with the hosted site


def _load_env():
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"\''))


_load_env()

WRITER_MODEL = os.getenv("CITESCOUT_WRITER_MODEL", "gemini-3.5-flash-lite")
JUDGE_MODEL = os.getenv("CITESCOUT_JUDGE_MODEL", "openai/gpt-oss-120b")

# Hard local caps, set below the reported free-tier limits. Calls beyond these are refused.
DAILY_CAP = {
    "gemini": int(os.getenv("CITESCOUT_GEMINI_CAP", "300")),
    "groq": int(os.getenv("CITESCOUT_GROQ_CAP", "600")),
}
# Minimum seconds between calls, to stay under per-minute limits.
MIN_INTERVAL = {"gemini": 4.5, "groq": 2.5}

SOURCES_PER_SUBQUESTION = 5
MAX_REFLECTIONS = 2
JUDGE_BATCH = 4
