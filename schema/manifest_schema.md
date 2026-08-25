# Run manifest schema (runs/<UTC-timestamp>/manifest.json)

The manifest is the **roof** of the provenance chain — it holds the sealed `provenance`
object plus the environment fingerprint; it is never itself a chain leaf.

| key | meaning |
|---|---|
| `run_id` | UTC timestamp `YYYYMMDDThhmmssZ` (the `runs/<id>/` dir name). |
| `git_commit` | `git rev-parse HEAD` at seal time (best-effort, may be null). |
| `environment.python` / `.platform` / `.pip_freeze` | reproduction fingerprint (context, not folded). |
| `pip_freeze` | duplicate of `environment.pip_freeze` at top level (canon reads either). |
| `stages_config` | path to the stage recipe (`configs/stages.json`). |
| `doi_anchor` | Zenodo **Version** DOI, filled at release (Fase 8); guarded against truncation. |
| `provenance` | the sealed object: `stage_order`, per-stage `hash` + `leaves`, `root`, `chain_head`. |

`chain_head` is the value citable alongside the paper. `runs/*/sha256sums.txt` lets any
third party run `sha256sum -c` with zero knowledge of this tool.
