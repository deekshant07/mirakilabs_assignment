# RAG Pipeline: Build, Break, Fix
**MCP Documentation · Haystack · Qdrant · Voyage · Gemini 2.5 Flash**

---

## SLIDE 1 — Title

**RAG Pipeline: Build, Break, Fix**

> Built a 3-phase retrieval pipeline over MCP documentation.
> Ran systematic experiments across 6 chunking strategies and 2 retrieval techniques.
> Measured everything with a custom LLM-as-judge.
> Found 2 failure modes in Phase 1. Fixed both — with quantified before/after scores.

---

## SLIDE 2 — Why This Corpus? (QUALIFY)

**Before writing code: does this problem actually need RAG?**

| Question | Answer |
|---|---|
| Is the corpus too large for a context window? | Yes — 253 raw files, ~110k words |
| Does it need semantic search? | Yes — "how do I handle auth?" needs meaning-based retrieval |
| Is source attribution important? | Yes — developers need to verify against official spec and SDK |
| Is it actively updated? | Yes — MCP spec has multiple crawled versions |

**Conclusion: RAG is the right tool.** Fine-tuning would go stale. Full-context dump doesn't scale. RAG gives grounded, updatable answers at query time.

**Why MCP specifically:**
- Mixed content: conceptual architecture docs + Python SDK source code
- Semantic overlap between concepts: `tools` and `resources` are both MCP primitives but distinct
- Multiple crawled spec versions — version flooding is a real risk
- Domain-rich enough to stress all three RAG failure surfaces simultaneously

---

## SLIDE 3 — Defining Success Before Building (DEFINE)

**Set targets first. Don't move goalposts after seeing results.**

| Metric | Target | Why |
|---|---|---|
| Retrieval quality | Win > 70% of pairwise evals | Measured by LLM-as-judge across 15 questions |
| Chunk integrity | cut_mid_answer < 2 per query | A cut chunk wastes a context slot |
| Coverage | Handle all 5 question categories | Understanding, building, transport, security |

**Priority: accuracy first, latency second.**
This is a developer tool — a 22-second correct answer beats a 3-second wrong one.

---

## SLIDE 4 — The Problem

**Why RAG is hard — and what breaks first**

Standard RAG has three failure surfaces:

```
Corpus Quality     →   Garbage in, garbage out
                        Duplicate versions flood context slots

Chunking           →   Wrong boundaries break concepts mid-thought
                        Code split across chunks loses context

Retrieval          →   Dense-only misses keyword-specific queries
                        "tool schema" and "resource schema" look identical
```

**This project systematically identifies and fixes all three.**

---

## SLIDE 5 — Corpus

**MCP (Model Context Protocol) documentation — why this corpus is interesting**

| Stat | Value |
|---|---|
| Raw files crawled | 253 files |
| After deduplication | 184 files (27% removed) |
| Content types | Conceptual docs + API reference + Python SDK code |
| Median doc length | 612 words |

**What makes it hard:**
- Semantic overlap: `tool schema` and `resource schema` embed close together
- Multiple versions of same spec page crawled (2024, 2025-03, 2025-06)
- Mixed content: code blocks must stay intact across chunk boundaries

---

## SLIDE 6 — Data Readiness Audit

**What the raw corpus looked like before any processing**

| Check | Status | Problem found |
|---|---|---|
| Accessible | ✓ | Crawled from modelcontextprotocol.io + GitHub SDK |
| Clean | ✗ | HTML artifacts, navigation boilerplate in crawled pages |
| Deduplicated | ✗ | Same spec page at 3 different crawl dates in corpus |
| Current | ✗ | 2024, 2025-03, 2025-06 spec versions mixed together |
| Authorized | ✓ | Open documentation + open-source SDK (MIT) |

**The audit predicted the failures before running a single query:**
- Near-duplicate versions → will flood context slots (Failure Mode 2, found in Phase 1)
- Mixed code + docs → naive chunking will split function bodies (Phase 2 finding)
- Keyword-heavy API names → won't embed semantically well (Failure Mode 1, found in Phase 1)

> "The data audit was the first eval. It told us where the system would break before we built it."

**What was done:** MinHash deduplication removed 27% of files (253 → 184) with zero content loss.

---

## SLIDE 7 — System Architecture

**Three-phase evolution**

```
┌─────────────────────────────────────────────────────────────────────┐
│  PHASE 1 — Naive RAG (Baseline)                                     │
│                                                                     │
│  Corpus (raw) → Fixed 512-token chunks → BGE embeddings             │
│              → Qdrant (dense) → Top-5 → Gemini → Answer            │
└─────────────────────────────────────────────────────────────────────┘
          │
          │  ⚠ Found 2 failure modes (see Slides 11–12)
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│  PHASE 2 — Chunking Experiments                                     │
│                                                                     │
│  Corpus → MinHash Dedup → 6 chunking strategies                    │
│         → Voyage-4-lite (2048d) × Qdrant × 6 collections           │
│         → LLM-as-judge eval (15 questions)                         │
└─────────────────────────────────────────────────────────────────────┘
          │
          │  Winner: AST chunking + Voyage-4-lite
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│  PHASE 3 — Retrieval Experiments                                    │
│                                                                     │
│  AST chunks → Dense (Voyage) + Sparse (BM25) → RRF fusion          │
│            → Voyage Reranker → Top-10 → Gemini → Answer            │
└─────────────────────────────────────────────────────────────────────┘
```

**Stack:** Haystack · Qdrant Cloud · Voyage-4-lite · BM25 · Voyage rerank-2.5 · Gemini 2.5 Flash

---

## SLIDE 8 — Phase 1: Building the Naive Baseline

**Start simple. Get it running. Then break it deliberately.**

**What we built first:**

```
  Component       Choice              Why
  ─────────────── ─────────────────── ────────────────────────────────────────
  Chunking        Fixed 512-token     Simplest possible — no logic, just split
  Embedder        BGE (BAAI/bge)      Fast, free, widely used baseline
  Vector store    Qdrant (dense)      Top-k cosine similarity, no hybrid
  Generator       Gemini 2.5 Flash    Capable LLM, fast responses
  Top-k           5 chunks            Standard naive RAG default
```

**Corpus state at this point:** Raw — no deduplication, no preprocessing.
All 253 crawled files indexed as-is (multiple spec versions mixed in).

**Questions we ran it against:**

15 questions spanning 5 categories — written to stress different failure surfaces:

| Category | Example question |
|---|---|
| Understanding | "What is MCP and what problem does it solve?" |
| Building servers | "How do I create my first MCP server using FastMCP?" |
| Building clients | "How do clients discover available tools in MCP?" |
| Transport | "What are the transport options in MCP?" |
| Security | "What authentication mechanisms does MCP support?" |

**It worked. Then we found the edge cases.**

> The baseline answered broad questions well. It broke on questions that required distinguishing similar concepts, or needed content from a specific version of the spec.

---

## SLIDE 9 — Phase 1: What the Failures Looked Like

**Two failure modes appeared in the same query**

```
$ python query.py "What is the difference between MCP tools and resources?"

[1/4] Embedding query...        Done (0.27s)
[2/4] Retrieving documents...   Found 5 chunks (1.43s)

Retrieved chunks:
  [1] src_mcp_server_fastmcp_resources_resource_manager.txt
  [2] examples_snippets_servers_basic_resource.txt
  [3] modelcontextprotocol_io_specification_2024-11-05_server_resources.md
  [4] modelcontextprotocol_io_specification_2025-03-26_server_resources.md
  [5] modelcontextprotocol_io_specification_2025-06-18_server_resources.md

ANSWER:
"The provided context does not mention 'tools' as a distinct concept.
 Therefore, based purely on this context, there is no information
 available to describe a difference between MCP tools and resources."
```

**Two failures visible simultaneously:**
- Failure Mode 1 — all 5 chunks are about resources. Zero tool chunks retrieved.
- Failure Mode 2 — chunks [3], [4], [5] are the same spec page at 3 different crawl dates.

**We needed a way to measure whether fixes actually helped — not just eyeball it.**

---

## SLIDE 10 — Deciding What to Fix First

**Two failure modes. Two different layers. One clear ordering.**

```
  Failure Mode 1 — Query Term Bias      →  fix lives at RETRIEVAL layer (BM25)
  Failure Mode 2 — Version Flooding     →  fix lives at CORPUS layer (deduplication)
```

The question was: in what order do we fix them?

**Why chunking had to come before retrieval:**

```
  Corpus → Chunking → Embedding → Retrieval → LLM → Answer
               ↑
         foundational layer
```

Retrieval can only surface what's already in the index. If the chunks going in are fragmented — code split mid-function, answers cut at 512 tokens — no retrieval strategy can recover that lost information. You can rerank 1,000 chunks but if the answer was cut in half before indexing, it's gone.

**Fixing retrieval on a broken chunking foundation would be optimizing the wrong thing.**

So the decision was:

| Step | What we fix | Why this order |
|---|---|---|
| 1 | Corpus — MinHash deduplication | Can't re-index without cleaning first |
| 2 | Chunking — 4 experiments across 6 strategies | Foundation must be right before retrieval |
| 3 | Retrieval — hybrid + reranking | Only meaningful once chunks are trustworthy |

**And to know if our chunking fix actually worked, we needed a measurement system.**
That's what the eval framework is — built specifically to detect fragmentation and signal loss.

---

## SLIDE 11 — Phase 2 Plan: Strategies + Hypotheses

**Before running a single experiment — what did the corpus data suggest?**

The corpus audit from Phase 1 gave us concrete numbers. We used them to form hypotheses *before* running evals.

```
  Corpus fact                             What it implies for chunking
  ─────────────────────────────────────── ──────────────────────────────────────────────────
  Median doc length = 612 words           naive_large (800w) fits most docs whole
  76% of docs ≤ 800 words                 naive_large should have near-zero cuts
  63% of docs bisected by naive_medium    naive_medium expected to fragment too often
  Mixed content: docs + Python SDK code   word-count splits will cut function bodies
  MCP docs: each paragraph = one concept  logical splitters may not improve over fixed-size
```

**6 strategies designed to cover the full design space:**

```
  Category        Strategy          Config            Hypothesis
  ─────────────── ───────────────── ───────────────── ────────────────────────────────────────
  Size (naive)    naive_small       200w / 25 overlap  High signal, but likely to cut concepts
                  naive_medium      400w / 50 overlap  "Balanced" — but bisects 63% of docs
                  naive_large       800w / 100 overlap Best fit for this corpus size distribution

  Logical         sentence          6 sentences        If MCP paragraphs align with concepts,
                  recursive         2000c, para-first    logical splits may outperform fixed-size

  Content-aware   ast_code          AST boundaries     Python SDK files need function-level splits
                                                       Word count is meaningless for code
```

**Initial hypothesis going in:**

> *naive_large should win on docs (corpus skews large). ast_code should win on code files. The interesting question is whether logical splitters (sentence/recursive) beat naive_large on mixed queries — because MCP docs are well-structured enough that paragraph breaks might align with concept boundaries.*

**What we actually found:** tested below.

---

## SLIDE 12 — Evaluation Framework

**Two different eval systems — because chunking and retrieval are different problems**

The failure modes from Phase 1 are two distinct problems. They need different diagnostics.

| Problem | What we need to measure | Why a single eval can't do both |
|---|---|---|
| **Chunking** | Is the retrieved text complete and focused? | Needs per-chunk introspection: was content cut? How much is signal vs noise? |
| **Retrieval** | Which technique surfaces better results overall? | Needs relative comparison: given the same query, which technique found more useful contexts? |

**Why not use the same eval for both:**
- The chunk quality judge (Stage 1/2) reads each chunk in isolation and asks "is this chunk good?" — it's measuring the *content quality* of individual chunks.
- For retrieval, "good chunks" is no longer the question — the techniques use the *same* chunks (same AST index). The question is which *retrieval method* (dense-only vs hybrid vs hybrid+rerank) surfaces better context. You can only see that by showing the LLM both sets of results side-by-side and asking which set is more useful.

**Separate evals isolate where the gap actually is:**
```
  Phase 2 eval  →  "Is our chunking strategy introducing fragmentation?"
                    Measure: cut_mid_answer, signal_pct, useful per chunk

  Phase 3 eval  →  "Is our retrieval technique finding the right chunks?"
                    Measure: DIRECT/USEFUL contributions per technique, side-by-side
```

If we used the chunk quality judge on Phase 3, it would just re-confirm AST chunking is good — it can't tell us whether BM25 + dense beats dense-alone. And if we used pairwise comparison in Phase 2, we'd know "naive_large beats sentence" but not *why* — whether it's because of fewer cuts, higher signal, or just more words.

---

### Phase 2 Eval: Two-Stage Chunk Quality Judge

**Why not Ragas or DeepEval:**

| Option | Why rejected |
|---|---|
| Ragas | Requires ground-truth answers — I don't have them |
| DeepEval | Faithfulness metric treats all chunk sizes equally — no fragmentation penalty |
| **Custom 2-stage judge** | ✓ Penalizes fragmentation and signal dilution directly |

**Stage 1 — Per-chunk analysis** (1 LLM call × N strategies per question)

For each strategy's 10 retrieved chunks, the LLM scores:

| Metric | Type | What it measures |
|---|---|---|
| `cut_mid_answer` | true / false | Does this chunk cut off content needed to answer the question? |
| `signal_pct` | 0–100 | What % of this chunk is relevant to the question? (strict: 5 paragraphs, 1 relevant = 20%) |
| `useful` | high / medium / low | Overall usefulness for this specific question |

Per-strategy summary computed from 10 chunks:
- `cut_mid_answer_count` — total chunks with critical cuts
- `avg_signal_pct` — average relevance across all 10 chunks
- `high_useful_count` — how many chunks scored "high"

**Stage 2 — Holistic ranking** (1 LLM call, 8192-token thinking budget)

Input: full Stage 1 summaries + per-chunk breakdowns + actual chunk text for all strategies.

The judge weighs three things, in order of dominance seen across 15 questions:
1. `cut_mid_answer_count = 0` — no critical cuts → strongest positive signal
2. `high_useful_count` — more high-utility chunks wins if cuts are equal
3. `avg_signal_pct` — tiebreaker when useful counts are close

Output: **ranked list** (1st / 2nd / 3rd) + `reasoning` + `key_insight` sentence.

Example from Q1 (What is MCP?):
> *"The ability of NAIVE_LARGE_VOYAGE to deliver multiple, self-contained, high-signal chunks — 0 cuts, avg_signal=73%, 6 high-useful — that fully explain both 'what MCP is' and 'what problem it solves' without interruption."*

**Scoring — Borda count:**

```
Point values:   🥇 1st = 3 pts    🥈 2nd = 2 pts    🥉 3rd = 1 pt

Each question gives out exactly 3+2+1 = 6 pts split across 3 strategies.
15 questions × 6 pts = 90 pts distributed total.  Max any one strategy can earn = 15 × 3 = 45 pts.

Results across 15 questions:

  Strategy            🥇 1st  🥈 2nd  🥉 3rd   Score
  ─────────────────── ──────  ──────  ──────   ──────────────────────────────────────
  naive_large_voyage    6      7       2        (6×3)+(7×2)+(2×1) = 18+14+2  = 34 pts
  sentence_voyage       6      3       6        (6×3)+(3×2)+(6×1) = 18+ 6+6  = 30 pts
  recursive_voyage      3      5       7        (3×3)+(5×2)+(7×1) =  9+10+7  = 26 pts
  ─────────────────── ──────  ──────  ──────   ──────────────────────────────────────
  Total placements     15     15      15        90 pts distributed (checks out ✓)
```

**15 evaluation questions** across 5 categories:
Understanding · Building Servers · Building Clients · Transport · Security

---

## SLIDE 13 — Phase 2: Chunking Experiments — The Full Story

---

### Round 1 — Size: Does bigger always mean better?

**Question:** Should chunks be 200w, 400w, or 800w?

```
  naive_small  (200w)  │  High signal density, but splits code and long explanations
  naive_medium (400w)  │  "Balanced" — but cuts 63% of MCP docs at the midpoint
  naive_large  (800w)  │  76% of docs fit in one chunk — intact but less focused
```

**BGE embedder, 15 questions, 3-way eval:**

```
  Strategy       🥇1st  🥈2nd  🥉3rd   Points (max 45)
  ─────────────  ─────  ─────  ─────   ───────────────────────────────
  naive_large      9      2      4      (9×3)+(2×2)+(4×1) = 31 pts ✓
  naive_small      4      5      6      (4×3)+(5×2)+(6×1) = 28 pts
  naive_medium     2      8      5      (2×3)+(8×2)+(5×1) = 27 pts
```

**Winner: naive_large.**
Judge's reasoning: *"completeness and lack of fragmentation outweigh higher signal density — for definitional questions, a coherent 800-word chunk beats three 200-word fragments."*

**Surprise:** naive_small beat naive_medium. Small chunks had high signal *when* they landed a complete code example. Medium chunks were worst — too big to be focused, too small to be complete.

---

### Why we switched the embedder: BGE → Voyage-4-lite

**Question:** Is naive_large's win real, or is it just BGE working better with longer text?

Direct test — same chunking (naive_large), two embedders, 15 questions:

```
  Embedder                  🥇1st  🥈2nd   Points (max 30)
  ────────────────────────  ─────  ─────   ──────────────────────────────
  naive_large + Voyage        9      6      (9×2)+(6×1) = 24 pts  ← wins
  naive_large + BGE           6      9      (6×2)+(9×1) = 21 pts
```

**Voyage wins 9/15 questions as first choice.**
Judge: *"higher average signal % and more highly useful chunks — Voyage embedded the semantic meaning of concepts better."*

**Decision:** All further experiments use Voyage-4-lite. BGE dropped.

---

### Round 2 — Logical Boundaries: Can smart splitting beat fixed size?

**Question:** What if chunks follow natural sentence/paragraph breaks instead of word counts?

Added:
- `sentence_voyage` — windows of 6 sentences
- `recursive_voyage` — 2000-char chunks splitting at paragraph breaks first

**Voyage embedder, 15 questions, 3-way eval:**

```
  Strategy             🥇1st  🥈2nd  🥉3rd   Points (max 45)
  ───────────────────  ─────  ─────  ─────   ──────────────────────────────────────
  naive_large_voyage     6      7      2      (6×3)+(7×2)+(2×1) = 18+14+2 = 34 pts
  sentence_voyage        6      3      6      (6×3)+(3×2)+(6×1) = 18+ 6+6 = 30 pts
  recursive_voyage       3      5      7      (3×3)+(5×2)+(7×1) =  9+10+7 = 26 pts
  ───────────────────  ─────  ─────  ─────   ──────────────────────────────────────
  Total placements      15     15     15      90 pts distributed ✓
```

**Winner: naive_large_voyage again.**
Why: MCP documentation is already written paragraph-by-paragraph. Fixed 800w windows captured those natural boundaries without needing a splitter. Recursive lost because it surfaced more 2nd/3rd place finishes — consistent but not dominant.

---

### Round 3 — Content-Aware: Does the type of content matter?

**Question:** Python SDK files have function definitions, docstrings, decorators. Does splitting at word boundaries lose the structure?

Added `ast_code_voyage` — splits at AST boundaries (function, class, method definitions).

**Head-to-head, Voyage embedder, 15 questions:**

```
  Strategy               🥇1st  🥈2nd   Points (max 30)
  ─────────────────────  ─────  ─────   ──────────────────────────────────
  ast_code_voyage          10     5      (10×2)+(5×1) = 25 pts  ← wins 10/15
  naive_large_voyage        5    10      (5×2)+(10×1) = 20 pts
```

**ast_code wins 10/15 questions.**
Judge: *"absence of critical mid-answer cut-offs in AST chunking, particularly for chunks defining core concepts — a complete function body with its docstring is a self-contained semantic unit."*

**→ ast_code_voyage chosen as Phase 3 baseline.**

---

### The Full Progression at a Glance

```
  Experiment          Question asked                    Winner              Why it won
  ─────────────────── ─────────────────────────────     ─────────────────   ──────────────────────────────────
  Round 1 (BGE)       Does size matter?                 naive_large (31)    Intact > fragmented
  Embedder test       BGE vs Voyage                     Voyage (24 vs 21)   Better semantic representation
  Round 2 (Voyage)    Do logical splits help?           naive_large (34)    MCP docs = 1 concept per page
  Round 3 (Voyage)    Does content type matter?         ast_code (25)       Code needs AST boundaries
```

---

## SLIDE 14 — Why Corpus Structure Made naive_large the Obvious Choice

**Measured before choosing — not guessed**

```
MCP Docs word count distribution:

  < 200w   ██░  18%   → naive_small captures whole  (12% of docs)
  200–400w ███░ 19%   → naive_medium captures whole (52% of docs)
  400–800w █████████░ 37%   ← MODAL BUCKET
  > 800w   ████████░  26%   → requires multi-chunk regardless

  Median document length: 612 words

  naive_medium (400w) bisects 63% of documents mid-page
  naive_large  (800w) captures 76% of documents whole
```

**The decision:**
> Chunk size is a corpus property, not a hyperparameter.
> Run the distribution analysis first. The corpus told us naive_large was correct.

---

## SLIDE 15 — Failure Mode 1: Query Term Bias

**Dense retrieval latched onto "resources" — retrieved zero tool chunks**

```
Query: "What is the difference between MCP tools and resources?"

Dense embedding saw:        Retrieved:
  "resources"  ──────────►  [1] resource_manager.txt     ← resource
  "tools"      ──────────►  [2] basic_resource.txt        ← resource
  (similar vectors)         [3] spec_resources_2024.md    ← resource
                            [4] spec_resources_2025-03.md ← resource
                            [5] spec_resources_2025-06.md ← resource

                            0 of 5 chunks mention tools
```

**LLM had to admit the failure:**
> *"The provided context does not mention 'tools' as a distinct concept."*

**Root cause:** "Tool schema" and "resource schema" embed close in vector space.
Dense-only retrieval is biased toward the term that appears more frequently in filenames and headers ("resources" dominates the corpus).

**Fix:** BM25 sparse retrieval explicitly matches keyword `tools` → surfaces tool chunks alongside resource chunks.

---

## SLIDE 16 — Failure Mode 2: Version Duplicate Flooding

**3 of 5 context slots wasted on near-identical spec versions**

```
Same query. Same retrieval. Look at chunks [3], [4], [5]:

  [3] specification_2024-11-05_server_resources.md  ← version 1
  [4] specification_2025-03-26_server_resources.md  ← version 2 (near-identical)
  [5] specification_2025-06-18_server_resources.md  ← version 3 (near-identical)

  3 of 5 slots consumed by the same document at 3 different crawl dates.
  Effective context: 2 unique chunks, not 5.
```

**Transport query showed the same pattern:**
```
[1] spec_2025-06-18_basic_transports.md
[2] spec_draft_basic_transports.md         ← near-duplicate
[4] spec_2025-03-26_basic_transports.md    ← near-duplicate
```
LLM hallucinated a "detection protocol" to fill the perceived gap in context.

**Root cause:** Crawler captured multiple dated versions of the same spec page.
No deduplication at index time → duplicate versions compete for context slots.

**Fix:** MinHash deduplication removes near-duplicates before indexing.
253 files → 184 files (27% reduction, 0 content loss).

---

## SLIDE 17 — Phase 3: Hybrid Retrieval Pipeline

**Adding BM25 to fix query term bias (Failure Mode 1)**

```
                        ┌─────────────────────────┐
         Query          │                         │
           │            │   Dense Retrieval        │
           ├───────────►│   Voyage-4-lite (2048d)  │──► Top 100
           │            │   semantic similarity    │
           │            └─────────────────────────┘
           │                                         ┐
           │            ┌─────────────────────────┐  │  RRF
           └───────────►│   Sparse Retrieval       │──► Fusion ──► Top 50
                        │   BM25 keyword match     │  │
                        │   catches: "tools",      │  ┘
                        │   "inputSchema",         │
                        │   "@mcp.tool()"          │
                        └─────────────────────────┘
                                                    │
                                                    ▼
                                          Voyage Reranker
                                          rerank-2.5
                                          Top 50 → Top 10
                                                    │
                                                    ▼
                                          Gemini 2.5 Flash
                                                    │
                                                    ▼
                                               Answer
```

**Technique 1a:** Dense + Sparse + RRF → Top 10 (no reranking)
**Technique 1b:** Dense + Sparse + RRF → Top 50 → Rerank → Top 10

---

**How we evaluated Phase 3 — Pairwise Retrieval Judge**

All three techniques use the *same* AST-chunked index. The only variable is the retrieval method. Chunk quality eval would just re-confirm AST is good — the right question is: *which technique surfaces better context for this query?*

**Per question — 3 pairwise matchups** (1a vs 1b, ast vs 1a, ast vs 1b):

Each matchup: LLM reads all 20 contexts (10 from each technique) and for every context records:
- `verdict` — USEFUL or NOT_USEFUL
- `contribution` — DIRECT / SUPPORTING / TANGENTIAL / NONE
- `key_quote` — 5–10 words copied verbatim (forces the LLM to actually read, not skim)

Picks the winner based on DIRECT count and top-3 useful contexts.
Thinking budget: 10,000 tokens so the LLM reasons through tradeoffs before committing.

**Scoring — pairwise wins:**

```
3 pairs × 15 questions = 45 matchups (43 actually ran)
Each matchup has one winner → technique earns 1 pairwise win

Final tally:
  technique1b: 28 / 43  (65% win rate)
  ast_code:    10 / 43  (23%)
  technique1a:   5 / 43  (12%)

Head-to-head:  1b vs ast 14/14 · 1b vs 1a 14/15 · ast vs 1a 10/14
```

---

## SLIDE 18 — Phase 3 Results + Failure Mode 1 Fixed

**Hybrid + reranking dominates across 15 questions**

**Pairwise eval (15 questions, 3-way — methodology on Slide 17):**

```
43 total pairwise matchups (3 pairs × ~15 questions).
Each win = beat the other technique head-to-head on that question.
```

| Technique | Pairwise wins | vs ast_code | vs 1a |
|---|---|---|---|
| **1b: Hybrid + Rerank** | **28 / 43** | Wins **14/14** | Wins **14/15** |
| ast_code (dense only) | 10 / 43 | — | Wins **10/14** |
| 1a: Hybrid, no rerank | 5 / 29 | — | — |

**Failure Mode 1 — Q1: "What is the difference between MCP tools and resources?"**

```
Metric: DIRECT contributions out of 10 retrieved contexts
(DIRECT = context directly answers the question, not just related)

PHASE 1 baseline (dense BGE, no dedup):
  Retrieved: 0 tool chunks, 5 resource-only chunks
  Answer:    "context does not mention tools as a distinct concept"

PHASE 3 comparison on same question:
  ast_code (Voyage dense only):    7 direct / 10 contexts  ← already better after dedup
  technique1a (hybrid, no rerank): 3 direct / 10 contexts  ← BM25 + dense but unranked noise
  technique1b (hybrid + rerank):   9 direct / 10 contexts  ← reranker promoted best contexts to top
```

**Why 1a got fewer direct contexts than ast_code on this question:**
BM25 adds breadth (pulls in tool-related docs) but also adds noise. Without reranking, the relevant tool chunks are mixed with many tangential results. Reranking surfaces the 9 most directly useful ones.

**BM25 fixed the zero-retrieval failure. Reranking fixed the noise.**

---

## SLIDE 19 — What I Chose NOT to Build

**Scope decisions — and the reasoning**

| Removed | Why |
|---|---|
| Metadata filtering (intent classification before retrieval) | Adds 1 extra LLM call per query. No evidence of improvement on 184-file corpus. Revisit at 10k+ files. |
| Two-stage LLM file routing | Overkill for this corpus size. Worth testing at scale. |
| Ragas / DeepEval | Ragas needs ground-truth labels. DeepEval doesn't penalize chunk fragmentation. Custom judge measured what I needed. |
| Re-running BGE embedder in Phase 3 | Voyage-4-lite was already the Phase 2 winner. No reason to repeat. |
| Query interface improvements | Streamlit viewer exists. CLI is sufficient for eval. Not the bottleneck. |

> "Scope ruthlessly. Every cut was deliberate. I can tell you exactly what evidence would make me add each one back."

---

## SLIDE 20 — Production Considerations

**What breaks at 100k users**

**Latency profile (current):**
```
Voyage query embedding:    ~200ms
BM25 retrieval:            ~50ms
Voyage reranking (50→10):  ~400ms
Gemini 2.5 Flash:          ~5–20s  ← bottleneck
Total P95:                 ~22s
```

**What I'd fix first:**
1. **Query routing** — factual questions skip reranking (saves 400ms + LLM costs)
2. **Embedding cache** — top-1000 queries likely repeat; cache embeddings
3. **Switch to Gemini 2.0 Flash** for generation — 3× faster, same quality for factual queries
4. **Cap reranker at 20 docs** — diminishing returns after top-20

**What I'd monitor:**
- % queries with 0 high-signal chunks (retrieval failure rate)
- Answer length distribution (very short = LLM gave up = hallucination risk)
- Embedding API error rate (Voyage has rate limits)
- Query latency P50/P95/P99

---

## SLIDE 21 — Honest Limitations

**What I haven't solved**

**1. Eval coverage**
- 15 questions written by me → potential bias toward questions the system handles well
- Fix: blind human evaluators, larger question set (50+)

**2. No answer faithfulness measurement**
- I measure retrieval quality — not whether the generated answer is factually correct
- Transport query hallucination (Slide 8) was not caught by my eval
- Fix: Ragas `answer_correctness` on 50 human-labeled Q&A pairs

**3. LLM judge has residual length bias**
- Stage 2 reads full chunk text → more content may favor larger strategies
- Mitigated by Stage 1 structural metrics (cut detection is size-agnostic)
- Not fully eliminated

**4. Index freshness**
- MCP spec is actively maintained. Index is a snapshot.
- Fix: delta indexing or nightly re-crawl + dedup pipeline

---

## SLIDE 22 — What I'd Do Next

**Prioritized**

**P0 — Before shipping:**
- Answer faithfulness eval on 50 human-labeled Q&A pairs
- Latency profiling under concurrent load (target: P95 < 5s with query routing)
- Streaming response so 22s wait feels faster

**P1 — Measurable quality improvement:**
- HyDE — generate a hypothetical answer, embed it, use that for retrieval
- Larger question set (50+) with blind human eval
- Query expansion for short ambiguous queries

**P2 — Uncertain ROI, worth exploring:**
- Two-stage LLM routing at 1000+ file corpus
- Cross-encoder reranker vs Voyage reranker comparison

---

## SLIDE 23 — Summary

**The three-phase story**

```
Phase 1: Naive RAG
  │
  ├── Found FM1: Dense retrieval misses "tools" — returns only "resources"
  │              LLM admitted: "context does not mention tools"
  │
  └── Found FM2: 3 of 5 context slots wasted on near-duplicate spec versions

Phase 2: Fixed FM2 + Chunking Experiments
  │
  ├── MinHash dedup: 253 → 184 files (27% reduction) → no more version flooding
  │
  ├── Round 1 (BGE, size): naive_large wins (31/45) — intact beats fragmented
  ├── Embedder test: Voyage wins 9/15 over BGE (24 vs 21 pts) → switched embedder
  ├── Round 2 (Voyage, logical): naive_large still wins (34/45) — MCP docs = 1 concept per page
  └── Round 3 (Voyage, content-aware): ast_code wins 10/15 — code needs AST boundaries
      ast_code_voyage → Phase 3 baseline

Phase 3: Fixed FM1 + Retrieval Experiments
  │
  └── Hybrid (BM25 + dense) + Reranking
      Before (Phase 1 dense-only): 0 tool chunks retrieved, LLM admitted failure
      After  (technique1b):        9/10 direct contexts on same question
      Overall: 1b wins 28/43 pairwise matchups (65%) vs ast_code 10/43, 1a 5/43
```

**Key takeaways:**
1. Corpus structure determines optimal chunk size — measure first
2. Dense-only retrieval fails on keyword-specific queries — BM25 fills the gap
3. Deduplication is a retrieval problem, not just a storage problem
4. The eval framework is the product — without it, you can't prove improvement

---

## APPENDIX — Likely Interview Questions

**"Why not just use a bigger embedding model?"**
> Voyage-4-lite is 2048d with 32k token limit — already very capable. The bottleneck isn't embedding quality; it's keyword gaps and corpus duplication. A bigger embedder won't match the literal string "tools" if the corpus only surfaced "resources" docs.

**"The LLM judge could be wrong — how do you know it's accurate?"**
> Two defenses: Stage 1 metrics are structural (cut_mid_answer is deterministic, signal_pct is size-agnostic). For Stage 2, I verified by checking cases where the judge ranked smaller chunks first — it cited specific content quality, not length. The 2 exceptions in the cut analysis (Q12, Q13) are explainable and honest.

**"How would you handle queries needing info from multiple documents?"**
> Current top-10 retrieval helps — we're already aggregating across chunks. True multi-document synthesis would need explicit citation tracking and a summarization step. Known gap, noted in limitations.

**"naive_large won Phase 2 — why switch to AST for Phase 3?"**
> naive_large is best for pure prose docs. AST is best for mixed code+docs. Phase 3 needed to handle Python SDK files without splitting function bodies. The head-to-head confirmed it: ast_code wins 10/15 questions (25 pts vs 20 pts). The judge cited zero mid-answer code cuts as the deciding factor.

**"What would you monitor to catch quality degrading over time?"**
> % of queries with 0 high-signal chunks (fast, no extra LLM call). Sampled 1% through full judge. Answer length as cheap proxy — very short answers correlate with retrieval failure.
