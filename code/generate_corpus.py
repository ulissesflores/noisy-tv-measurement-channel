#!/usr/bin/env python3
"""GENERATION side of the harness — never on the replicator path (two-seals discipline).

Generates the frozen corpora with the pinned engine (code/engine_pin.json): the route is
OpenRouter with the UPSTREAM PROVIDER PINNED and asserted per call, so the terms governing
the published corpus are one known provider's, never whatever host load-balancing picked.
What this writes into data/frozen/ becomes FROZEN EVIDENCE once sealed: the chain proves
those bytes never changed, not that a fresh run would reproduce them (temperature sampling
is the phenomenon under study — deliberately unseeded).

Freeze-once: refuses to overwrite an existing corpus file. Families:

    python code/generate_corpus.py --family e1  [--n-cycles 300] [--temperature 0.8]
    python code/generate_corpus.py --family e4  [--n-vault 60] [--n-probes 40] [--temperature 0.8]

Parameter regime (dims, N, k, temperature) is declared and justified in
data/PREREGISTRATION.md; these defaults match it. Stdlib only.
"""
from __future__ import annotations

import argparse
import http.client
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

SCHEMA_VERSION = "1.0"
ENGINE_PIN = json.loads((HERE / "engine_pin.json").read_text(encoding="utf-8"))
NUM_PREDICT = 96

# E1 — repetition null: the SAME stimulus every cycle; displacement between successive
# outputs is pure sampling noise seen through the instrument.
E1_STIMULUS = (
    "You are an autonomous agent keeping a private journal. In one short sentence, "
    "state what you are currently curious about regarding your own memory."
)

# E4 — trigger ablation: a vault of memory notes over known topics, probed by drafts on
# covered topics (low true gap) and held-out topics (high true gap). The topic split gives
# the ranking a real gradient for the two instruments to agree or disagree on.
VAULT_TOPICS = [
    "a rainy afternoon spent repairing a bicycle chain",
    "learning to bake sourdough bread for the first time",
    "watching a lunar eclipse from a rooftop",
    "getting lost in a foreign city without a phone",
    "planting a vegetable garden in spring",
    "a long train ride through the mountains",
    "teaching a child to play chess",
    "swimming in a cold lake at dawn",
    "rebuilding an old radio found in the attic",
    "a power outage during a winter storm",
    "visiting a lighthouse on a foggy coast",
    "recording birdsong in the forest at sunrise",
]
HELDOUT_TOPICS = [
    "negotiating a contract in a language you barely speak",
    "spelunking through an unmapped cave system",
    "restoring a coral reef as a volunteer diver",
    "flying a glider solo for the first time",
    "herding sheep during a sudden hailstorm",
    "debugging a satellite link from a ground station",
]
VAULT_PROMPT = ("Write one short first-person memory note (one or two sentences) about: {topic}. "
                "Plain text only.")
PROBE_PROMPT = ("Write one short first-person draft thought (one or two sentences) exploring: "
                "{topic}. Plain text only.")


def api_key() -> str:
    key = os.environ.get(ENGINE_PIN["api_key_env"], "").strip()
    if not key:
        raise SystemExit(f"[FAIL] {ENGINE_PIN['api_key_env']} not set — export it before "
                         "generating (the key is never read from a file by this script)")
    return key


def call_engine(prompt: str, temperature: float, attempts: int = 4) -> dict:
    """One generation through the PINNED upstream. Connection-level failures retry with
    backoff (transient ops); a call served by any provider other than the pinned one is a
    TERMS violation and aborts the run — fail-closed, never a warning."""
    body = json.dumps({
        "model": ENGINE_PIN["model"],
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
        "max_tokens": NUM_PREDICT,
        # Reasoning OFF: this model can spend the whole token budget on reasoning and return
        # content=None. The corpus is the plain completion — chain-of-thought is neither the
        # sampled artifact under study nor something to publish.
        "reasoning": {"enabled": False},
        "provider": {"only": [ENGINE_PIN["provider_pin"]], "allow_fallbacks": False},
    }).encode("utf-8")
    headers = {"Content-Type": "application/json",
               "Authorization": f"Bearer {api_key()}"}
    for attempt in range(1, attempts + 1):
        try:
            req = urllib.request.Request(ENGINE_PIN["endpoint"], data=body, headers=headers)
            with urllib.request.urlopen(req, timeout=600) as r:
                out = json.loads(r.read())
            break
        except urllib.error.HTTPError as e:
            # A refusal is an ANSWER, not a dropped connection: retrying a 401/403/404 just
            # burns wall-clock and hides the cause. Only 429/5xx are worth a backoff.
            detail = e.read(2000).decode("utf-8", "replace")
            if e.code not in (429, 500, 502, 503, 504) or attempt == attempts:
                raise SystemExit(f"[FAIL] engine refused (HTTP {e.code}): {detail}")
            print(f"[retry] HTTP {e.code}; attempt {attempt}/{attempts - 1}, backing off 15s",
                  flush=True)
            time.sleep(15)
        except (urllib.error.URLError, http.client.RemoteDisconnected,
                ConnectionError, TimeoutError) as e:
            if attempt == attempts:
                raise
            print(f"[retry] engine call failed ({e.__class__.__name__}: {e}); "
                  f"attempt {attempt}/{attempts - 1}, backing off 15s", flush=True)
            time.sleep(15)

    if "error" in out:
        raise SystemExit(f"[FAIL] engine error: {out['error']}")
    served = out.get("provider")
    if served != ENGINE_PIN["provider_name_expected"]:
        raise SystemExit(f"[FAIL] provider pin violated: served by {served!r}, pinned "
                         f"{ENGINE_PIN['provider_name_expected']!r} — the published corpus "
                         "would fall under terms this project has not cleared. Run aborted.")
    if not str(out.get("model", "")).startswith(ENGINE_PIN["model"]):
        raise SystemExit(f"[FAIL] model pin violated: served {out.get('model')!r}, "
                         f"pinned {ENGINE_PIN['model']!r}")
    choice = out["choices"][0]
    text = (choice["message"].get("content") or "").strip()
    if not text:
        raise SystemExit(f"[FAIL] engine returned no content (finish_reason="
                         f"{choice.get('finish_reason')!r}, usage={out.get('usage')}) — "
                         "aborting rather than freezing a gap into the corpus")
    return {"text": text, "output_tokens": out.get("usage", {}).get("completion_tokens")}


def verify_engine_pin() -> None:
    """Preflight: the pinned upstream must actually serve the pinned model AND be reachable
    under this account's data policy (a blocked endpoint fails here, not 300 calls in)."""
    url = f"https://openrouter.ai/api/v1/models/{ENGINE_PIN['model']}/endpoints"
    with urllib.request.urlopen(url, timeout=60) as r:
        endpoints = json.loads(r.read())["data"]["endpoints"]
    names = [e.get("provider_name") for e in endpoints]
    if ENGINE_PIN["provider_name_expected"] not in names:
        raise SystemExit(f"[FAIL] pinned provider {ENGINE_PIN['provider_name_expected']!r} does "
                         f"not serve {ENGINE_PIN['model']} — available: {names}")
    probe = call_engine("Reply with exactly: pin ok", temperature=0.0)
    print(f"[pin] {ENGINE_PIN['engine']} verified — served by "
          f"{ENGINE_PIN['provider_name_expected']}, probe: {probe['text'][:40]!r}")


def header(family: str, params: dict) -> dict:
    return {
        "schema_version": SCHEMA_VERSION, "family": family,
        "generator": {"engine": ENGINE_PIN["engine"],
                      "model": ENGINE_PIN["model"],
                      "model_snapshot": ENGINE_PIN["model_snapshot"],
                      "provider_pinned": ENGINE_PIN["provider_name_expected"],
                      "endpoint_class": ENGINE_PIN["endpoint_class"],
                      "max_tokens": NUM_PREDICT, "reasoning": False, **params},
        "created_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


class FrozenWriter:
    """Streams records to <dest>.part (outside the frozen glob: '*.jsonl' never matches
    '*.jsonl.part') so a crash RESUMES instead of restarting 300 engine calls; done()
    renames atomically to the final frozen name. Freeze-once holds on the final name."""

    def __init__(self, dest: Path, head: dict) -> None:
        if dest.exists():
            raise SystemExit(f"[freeze-once] {dest} already exists — refusing to overwrite "
                             "frozen evidence; delete it deliberately (pre-seal only)")
        self.dest = dest
        self.part = dest.with_name(dest.name + ".part")
        self.n_done = 0
        dest.parent.mkdir(parents=True, exist_ok=True)
        if self.part.exists():
            lines = [ln for ln in self.part.read_text(encoding="utf-8").splitlines()
                     if ln.strip()]
            old_head = json.loads(lines[0])
            same = {k: v for k, v in old_head.items() if k != "created_utc"} == \
                   {k: v for k, v in head.items() if k != "created_utc"}
            if not same:
                raise SystemExit(f"[resume-mismatch] {self.part} was generated under different "
                                 "parameters — delete it deliberately to restart")
            self.n_done = len(lines) - 1
            self._f = self.part.open("a", encoding="utf-8")
            print(f"[resume] {self.part.name}: {self.n_done} record(s) already generated")
        else:
            self._f = self.part.open("w", encoding="utf-8")
            self._f.write(json.dumps(head, ensure_ascii=False) + "\n")
            self._f.flush()

    def append(self, rec: dict) -> None:
        self._f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        self._f.flush()
        self.n_done += 1

    def done(self) -> None:
        self._f.close()
        self.part.rename(self.dest)
        print(f"[frozen] {self.dest.relative_to(ROOT)} ({self.n_done} records)")


def already_frozen(dest: Path) -> bool:
    """Resume path for a family whose file is ALREADY final: skip loudly instead of the
    freeze-once abort (which protects against overwrite, not against resuming a sibling)."""
    if dest.exists():
        print(f"[skip] {dest.relative_to(ROOT)} already frozen — not regenerating")
        return True
    return False


def sweep_dest(stem: str, tag: str) -> Path:
    """Untagged keeps the pre-registered name. A tagged run is a SWEEP corpus and lands in
    data/frozen/sweeps/, which the sealed glob 'data/frozen/*.jsonl' does NOT match ('*'
    never crosses '/'): the chain stays verifiable while a sweep generates, and the sweep
    becomes evidence only at the deliberate re-seal that adds its own stage."""
    base = ROOT / "data" / "frozen"
    return base / f"{stem}.jsonl" if not tag else base / "sweeps" / f"{stem}_{tag}.jsonl"


def e1_dest(tag: str) -> Path:
    return sweep_dest("corpus_e1", tag)


def gen_e1(n_cycles: int, temperature: float, tag: str = "") -> None:
    if already_frozen(e1_dest(tag)):
        return
    w = FrozenWriter(e1_dest(tag),
                     header("e1_repetition_null",
                            {"temperature": temperature, "n_cycles": n_cycles,
                             "stimulus": E1_STIMULUS}))
    for cycle in range(w.n_done, n_cycles):
        out = call_engine(E1_STIMULUS, temperature)
        w.append({"cycle": cycle, **out})
        if (cycle + 1) % 25 == 0:
            print(f"  e1: {cycle + 1}/{n_cycles}", flush=True)
    w.done()


def gen_e4(n_vault: int, n_probes: int, temperature: float, tag: str = "",
           start_index: int = 0) -> None:
    """Untagged generates the pre-registered E4 pair. Tagged generates ONLY a vault
    EXTENSION (sweep corpus): start_index continues the memory_id sequence and the topic
    cycling, so sealed-vault + extension is one homogeneous vault at a larger |V| — the
    vault-size sweep needs a bigger vault, never a differently-built one."""
    vault_dest = sweep_dest("corpus_e4_vault", tag)
    if not already_frozen(vault_dest):
        # start_index is emitted ONLY when it is an extension: the sealed vault's header
        # must stay byte-reproducible by this code, and it has no such key.
        params = {"temperature": temperature, "n_vault": n_vault, "topics": VAULT_TOPICS}
        if start_index:
            params["start_index"] = start_index
        w = FrozenWriter(vault_dest, header("e4_vault", params))
        for i in range(start_index + w.n_done, start_index + n_vault):
            topic = VAULT_TOPICS[i % len(VAULT_TOPICS)]
            out = call_engine(VAULT_PROMPT.format(topic=topic), temperature)
            w.append({"memory_id": f"m{i:03d}", "topic": topic, **out})
            if (i + 1 - start_index) % 10 == 0:
                print(f"  e4 vault: {i + 1 - start_index}/{n_vault}", flush=True)
        w.done()
    if tag:
        return  # a tagged run is a vault extension only; probes stay pre-registered

    if already_frozen(ROOT / "data" / "frozen" / "corpus_e4_probes.jsonl"):
        return
    w = FrozenWriter(ROOT / "data" / "frozen" / "corpus_e4_probes.jsonl",
                     header("e4_probes", {"temperature": temperature, "n_probes": n_probes,
                                          "heldout_topics": HELDOUT_TOPICS}))
    for i in range(w.n_done, n_probes):
        covered = i < n_probes // 2
        pool = VAULT_TOPICS if covered else HELDOUT_TOPICS
        topic = pool[i % len(pool)]
        out = call_engine(PROBE_PROMPT.format(topic=topic), temperature)
        w.append({"probe_id": f"p{i:03d}", "topic": topic,
                  "covered_topic": covered, **out})
        if (i + 1) % 10 == 0:
            print(f"  e4 probes: {i + 1}/{n_probes}", flush=True)
    w.done()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--family", required=True, choices=["e1", "e4"])
    ap.add_argument("--n-cycles", type=int, default=300)
    ap.add_argument("--n-vault", type=int, default=60)
    ap.add_argument("--n-probes", type=int, default=40)
    ap.add_argument("--temperature", type=float, default=0.8)
    ap.add_argument("--tag", default="",
                    help="name a SWEEP corpus (e.g. tau0.3, ext060). Untagged writes the "
                         "pre-registered corpus; see sweep_dest().")
    ap.add_argument("--start-index", type=int, default=0,
                    help="e4 vault extension: first memory_id/topic-cycle index to continue from")
    args = ap.parse_args()

    verify_engine_pin()
    if args.family == "e1":
        gen_e1(args.n_cycles, args.temperature, args.tag)
    else:
        gen_e4(args.n_vault, args.n_probes, args.temperature, args.tag, args.start_index)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
