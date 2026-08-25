#!/usr/bin/env python3
"""Build the provenance chain over this run's artifacts and seal a run manifest.

Full-spine chain (operator design, ratified 2026-07-19): environment -> code -> prereg ->
data -> scores -> figures -> paper. The environment is sealed as a FROZEN env.json file on
disk (hash of literal file bytes -> ROOT stays recomputable on any machine). env.json is
written only if absent; pass --reseal-env to deliberately refresh it (replicators never
need this — their environment goes to env-replicated.json via run_all, not here).

Writes runs/<UTC-timestamp>/{manifest.json, chain.json, sha256sums.txt}. The manifest is
the roof (sealed provenance + context); never a chain leaf. Pure stdlib.

    python scripts/build_run.py [--prev <prev_chain_head>] [--reseal-env] [--notes "..."]
"""
from __future__ import annotations

import argparse
import json
import platform
import re
import subprocess
import sys
from datetime import UTC, datetime
from importlib import metadata as im
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import provenance_chain as pc  # noqa: E402


def declared_requirements() -> set[str]:
    """Package names this replication package actually declares (both tracks)."""
    names = set()
    for fn in ("requirements.txt", "requirements-full.txt"):
        path = ROOT / fn
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.split("#", 1)[0].strip()
            if line:
                names.add(re.split(r"[<>=!~\[]", line,
                                   maxsplit=1)[0].strip().lower().replace("_", "-"))
    return names


def pip_freeze(scoped: bool = True) -> list[str]:
    """Frozen environment. SCOPED by default to this package's declared dependencies and
    their transitive closure: the genesis stage must describe THIS package, not an inventory
    of every tool on the sealing machine (which would leak the operator's private toolchain
    and make the ROOT hostage to unrelated installs)."""
    versions, requires = {}, {}
    for d in im.distributions():
        name = d.metadata.get("Name")
        if not name:
            continue
        key = name.lower().replace("_", "-")
        versions[key] = f"{name}=={d.version}"
        # Skip OPTIONAL extras ("pytest; extra == 'test'"): walking them drags the whole dev
        # toolchain (mypy, azure-*, ...) back into the genesis — the leak this scoping removes.
        requires[key] = [re.split(r"[<>=!~\[; ]", r, maxsplit=1)[0].strip().lower().replace("_", "-")
                         for r in (d.requires or []) if "extra ==" not in r]
    if not scoped:
        return sorted(versions.values())
    wanted, frontier = set(), list(declared_requirements())
    while frontier:
        key = frontier.pop()
        if key in wanted or key not in versions:
            continue
        wanted.add(key)
        frontier.extend(requires.get(key, []))
    return sorted(versions[k] for k in wanted)


def instance_origin_hashes() -> dict[str, str]:
    """Second, INDEPENDENT anchor for the private originals: the manifest repeats every
    export's origin_sha256 alongside the chain that seals the export file itself. Promised by
    schema/dataset_schema.md, README and REPRODUCIBILITY — implemented here so the promise is
    true rather than transitive."""
    out = {}
    for p in sorted((ROOT / "data" / "frozen" / "instance-evidence").glob("*.json")):
        try:
            env = json.loads(p.read_text(encoding="utf-8"))
            out[p.name] = env["origin_sha256"]
        except (OSError, json.JSONDecodeError, KeyError) as e:
            raise SystemExit(f"[FAIL] cannot read origin_sha256 from {p}: {e}")
    return out


def git_commit() -> str | None:
    try:
        r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                           capture_output=True, text=True, check=True)
        return r.stdout.strip()
    except Exception:
        return None


def write_env_json(path: Path, reseal: bool) -> bool:
    """Write the FROZEN environment file (genesis stage). Only if absent, unless --reseal-env.
    Returns True if (re)written."""
    if path.exists() and not reseal:
        return False
    env = {
        "_comment": "Frozen environment seal (genesis stage of the provenance chain). "
                    "Written at seal time by scripts/build_run.py; replicator environments "
                    "go to env-replicated.json, never here. SCOPED: only this package's "
                    "declared dependencies and their transitive closure. Host platform is "
                    "deliberately NOT here - it varies by machine and would make the ROOT "
                    "machine-bound; it is recorded in the run manifest (informational, "
                    "never a chain leaf).",
        "python_major_minor": ".".join(platform.python_version_tuple()[:2]),
        "pip_freeze": pip_freeze(),
    }
    path.write_text(json.dumps(env, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return True


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prev", default="", help="previous run chain_head (empty for genesis)")
    ap.add_argument("--reseal-env", action="store_true",
                    help="deliberately rewrite the frozen env.json before sealing")
    ap.add_argument("--notes", default="full-spine seal (env->code->prereg->data->scores->figures->paper); "
                                       "empty optional stages seal the empty tree until Fase 6/7")
    args = ap.parse_args()

    wrote = write_env_json(ROOT / "env.json", args.reseal_env)
    if wrote:
        print("[env] env.json written (frozen genesis)")

    stages_path = ROOT / "configs" / "stages.json"
    stages_cfg = json.loads(stages_path.read_text(encoding="utf-8"))
    prov = pc.build_chain(ROOT, stages_cfg, args.prev)

    run_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    run_dir = ROOT / "runs" / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    manifest = {
        "run_id": run_id,
        "git_commit": git_commit(),
        "git_commit_scope": "PRIVATE monorepo (research-lab) - this SHA does NOT resolve in "
                            "the public repository. Superseded at extraction: the release "
                            "re-seals a run inside the standalone repo.",
        "environment_informational": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "machine": platform.machine(),
            "note": "Host-varying context; NOT part of the sealed genesis (env.json).",
        },
        "pip_freeze": pip_freeze(),
        "instance_evidence_origin_sha256": instance_origin_hashes(),
        "stages_config": "configs/stages.json",
        "doi_anchor": None,
        "notes": args.notes,
        "provenance": prov,
    }
    (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (run_dir / "chain.json").write_text(json.dumps(prov, indent=2) + "\n", encoding="utf-8")
    n = pc.write_sha256sums(prov, run_dir / "sha256sums.txt")
    print(f"[OK] sealed run {run_id}: root={prov['root'][:16]} chain_head={prov['chain_head'][:16]} ({n} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
