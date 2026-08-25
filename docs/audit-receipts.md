# Audit receipts — gate constants in deployed systems (Table 8 of the paper)

The paper's Section 8 audits how deployed agent-memory systems set the gates that govern
writing, retrieval or reflection, and promises that "permalinks and commit hashes ship in
the replication repository". This file is that shipment.

**Method, stated exactly.** Retrieval date **2026-08-03**. The sample is one of
convenience, not a census — rule of pertinence: public code with a write or retrieval gate
governed by a similarity or surprise score, the gate locatable at a `path:LINE` under a
pinned commit with a resolvable permalink. Every `path:LINE` below was opened **against
the pinned SHA** (`gh api .../contents/<path>?ref=<sha>`, line addressed directly), not
against a moving default branch. The "basis stated" verdicts come from four identical
searches run in every repository (`noise floor`, `calibration`, `calibrate threshold`,
`threshold ablation`) plus a reading of the tests where they exist; a "none" is therefore
**limited to that term set**, and declared as such. Permalink formula:
`https://github.com/<repo>/blob/<sha>/<path>#L<line>`.

## Pinned commits

```
mem0ai/mem0                          c90bdbdce078f46d768c44031ce77a1b93dbc3f6
crewAIInc/crewAI                     c8f441cffa1c9412003a1f535ba464a39b4de60d
getzep/graphiti                      899cb40d043b3f085917a69d95f26ed5ea24f411
joonspk-research/generative_agents   fe05a71d3e4ed7d10bf68aa4eda6dd995ec070f4
aurelio-labs/semantic-router         ec1dec7595eb9688bd2e79abed8ad2d9e11c1da5
agiresearch/A-mem                    ceffb860f0712bbae97b184d440df62bc910ca8d
letta-ai/letta                       ff19ffeafeb54bd2a7dc5d4a552f10191732a235
MineDojo/Voyager                     55e45a880755d0c8c66ca7fb5fe7962ac8974f89
em-llm/EM-LLM-model                  edb2e4a6988c0c2a15637d380e81f04f1a1a531a
```

## Block A — hard-coded gate constants (Table 8 rows)

| System | Constant and role | Receipt |
|---|---|---|
| mem0 | `if similarity < 0.5: continue` — hard similarity cut in the entity boost, not reachable by config (async mirror at `main.py:3407`) | [mem0/memory/main.py#L1764](https://github.com/mem0ai/mem0/blob/c90bdbdce078f46d768c44031ce77a1b93dbc3f6/mem0/memory/main.py#L1764) |
| mem0 | `threshold: float = 0.1` — public overridable default of `Memory.search` (internal guard at `:1602`, async mirrors `:3002`, `:3252`) | [mem0/memory/main.py#L1356](https://github.com/mem0ai/mem0/blob/c90bdbdce078f46d768c44031ce77a1b93dbc3f6/mem0/memory/main.py#L1356) |
| crewAI | `score_threshold: float = Field(default=0.6, ...)` — relevance cut on every retrieved knowledge/memory item | [knowledge_config.py#L13-L14](https://github.com/crewAIInc/crewAI/blob/c8f441cffa1c9412003a1f535ba464a39b4de60d/lib/crewai/src/crewai/knowledge/knowledge_config.py#L13-L14) |
| graphiti (Zep) | `NODE_DEDUP_COSINE_MIN_SCORE = 0.6` — node-dedup cosine minimum: decides whether a fact is new | [node_operations.py#L65](https://github.com/getzep/graphiti/blob/899cb40d043b3f085917a69d95f26ed5ea24f411/graphiti_core/utils/maintenance/node_operations.py#L65) |
| Generative Agents | `self.importance_trigger_max = 150` — the reflection trigger (fires in `cognitive_modules/reflect.py:152`) | [scratch.py#L61](https://github.com/joonspk-research/generative_agents/blob/fe05a71d3e4ed7d10bf68aa4eda6dd995ec070f4/reverie/backend_server/persona/memory_structures/scratch.py#L61) |
| Generative Agents | `gw = [0.5, 3, 2]` — retrieval weights, with two alternatives left commented out on the lines above (`# gw = [1, 1, 1]`, `# gw = [1, 2, 1]`) | [retrieve.py#L242-L244](https://github.com/joonspk-research/generative_agents/blob/fe05a71d3e4ed7d10bf68aa4eda6dd995ec070f4/reverie/backend_server/persona/cognitive_modules/retrieve.py#L242-L244) |
| semantic-router | per-encoder cuts `score_threshold: float = 0.3` (Cohere) and `0.5` (Ollama); `fit()` tunes thresholds per label — the partial counterexample (accuracy, not noise) | [cohere.py#L26](https://github.com/aurelio-labs/semantic-router/blob/ec1dec7595eb9688bd2e79abed8ad2d9e11c1da5/semantic_router/encoders/cohere.py#L26) · [ollama.py#L33](https://github.com/aurelio-labs/semantic-router/blob/ec1dec7595eb9688bd2e79abed8ad2d9e11c1da5/semantic_router/encoders/ollama.py#L33) · [base.py#L1683](https://github.com/aurelio-labs/semantic-router/blob/ec1dec7595eb9688bd2e79abed8ad2d9e11c1da5/semantic_router/routers/base.py#L1683) |
| A-MEM | `evo_threshold: int = 100` — memory-evolution trigger by count (fires at `memory_system.py:262`); encoder `all-MiniLM-L6-v2` — the same family as the paper's 384-d instrument | [memory_system.py#L97](https://github.com/agiresearch/A-mem/blob/ceffb860f0712bbae97b184d440df62bc910ca8d/agentic_memory/memory_system.py#L97) |

## Block B — no threshold at all: the score is retrieved and discarded

| System | What happens | Receipt |
|---|---|---|
| Letta (MemGPT) | top-k recall with fixed hybrid weights `vector_weight: float = 0.5, fts_weight: float = 0.5`; no similarity floor (mirrors at `:918-919`, `:1068-1069`) | [tpuf_client.py#L800-L801](https://github.com/letta-ai/letta/blob/ff19ffeafeb54bd2a7dc5d4a552f10191732a235/letta/helpers/tpuf_client.py#L800-L801) |
| Voyager | similarity score requested and discarded on unpack: `docs_and_scores = ...similarity_search_with_score(...)` then `for doc, _ in docs_and_scores:` | [skill.py#L119](https://github.com/MineDojo/Voyager/blob/55e45a880755d0c8c66ca7fb5fe7962ac8974f89/voyager/agents/skill.py#L119) · [skill.py#L125](https://github.com/MineDojo/Voyager/blob/55e45a880755d0c8c66ca7fb5fe7962ac8974f89/voyager/agents/skill.py#L125) |

## Outside the denominator (related work in the paper, not Table 8)

- **EM-LLM** — the surprise gate is auto-normalized in a moving window, yet
  `surprisal_threshold_gamma: 1.0` sits on **line 26 of all five backbone configs**
  (`config/llama3.yaml`, `config/llama31.yaml`, `config/mistral.yaml`,
  `config/phi35_mini.yaml`, `config/phi3_mini.yaml`) at the pinned commit — the same bare
  constant transplanted across five backbones whose surprise scales differ. Searches for
  `noise floor` and `calibrat` in the repository: 0 files. Re-verified against the pinned
  SHA on 2026-08-13.
  [config/llama3.yaml#L26](https://github.com/em-llm/EM-LLM-model/blob/edb2e4a6988c0c2a15637d380e81f04f1a1a531a/config/llama3.yaml#L26)
- **SAGE** — offline threshold calibration against task data (S. Wang et al., 2026); a
  literature reference, not a repository receipt. It calibrates against the distribution
  of *content*, not against the resampling variance of its own instrument — the boundary
  the paper draws.

## Declared gaps (absence of evidence, stated as such)

- LangChain, LlamaIndex and AutoGPT were **not swept** — a declared gap, not a verdict.
- `chroma-core/chroma` and `neuml/txtai` are vector substrate, not novelty gates — out of
  scope by the rule of pertinence; the search for Chroma's default distance metric hit an
  API rate limit at retrieval time and remains **UNVERIFIED**.
- The "basis stated: none" verdicts are bounded by the four-term search set above.
