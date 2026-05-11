
"""
Pairwise Retrieval Evaluation Viewer
=============================================

Streamlit app for viewing pairwise retrieval quality evaluations.
Unified 3-column view: one column per technique, all data together.

Usage:
    streamlit run phase3_retrieval/experiments/05_pairwise_eval_viewer.py
"""

import streamlit as st
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Path resolution
SCRIPT_DIR = Path(__file__).resolve().parent
RETRIEVAL_DIR = SCRIPT_DIR.parent
EVALUATIONS_DIR = RETRIEVAL_DIR / "evaluations"

# Page config
st.set_page_config(
    page_title="Retrieval Evaluation",
    page_icon="⚖️",
    layout="wide"
)


def load_evaluation_file(file_path: str) -> Dict:
    """Load evaluation results from JSON file."""
    with open(file_path, 'r') as f:
        return json.load(f)


def load_rag_results(file_path: str) -> Optional[Dict]:
    """Load RAG results from stored path."""
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def get_short_name(technique: str) -> str:
    """Get short display name for technique."""
    if ":" in technique:
        return technique.split(":")[-1].strip()
    return technique


def get_very_short_name(technique: str) -> str:
    """Get abbreviated name for tags."""
    short = get_short_name(technique)
    if "Hybrid" in short and "Voyage" in short:
        return "Hybrid+Rerank"
    elif "Metadata" in short:
        return "Metadata"
    elif "Two-Stage" in short:
        return "Two-Stage"
    return short[:12]


def get_technique_rank(evaluations: Dict, question_id: int, techniques: List[str]) -> Dict[str, int]:
    """Get rank (1,2,3) for each technique based on pairwise wins."""
    wins = {t: 0 for t in techniques}
    for key, eval_result in evaluations.items():
        if eval_result.get("question_id") == question_id:
            winner = eval_result.get("winner")
            if winner in wins:
                wins[winner] += 1

    sorted_techs = sorted(techniques, key=lambda t: wins[t], reverse=True)
    return {t: idx + 1 for idx, t in enumerate(sorted_techs)}


def get_context_verdicts(evaluations: Dict, question_id: int, technique: str, context_idx: int) -> List[Dict]:
    """
    Get ALL verdicts for a context from all pairwise comparisons.
    Returns list of: {opponent, verdict, contribution, key_quote, is_best}
    """
    verdicts = []

    for key, eval_result in evaluations.items():
        if eval_result.get("question_id") != question_id:
            continue

        tech_a = eval_result.get("technique_a")
        tech_b = eval_result.get("technique_b")
        context_analysis = eval_result.get("context_analysis", {})
        comparison = eval_result.get("comparison", {})
        best_ctx = comparison.get("best_single_context", "")

        if technique == tech_a:
            ctx_key = f"A{context_idx}"
            opponent = tech_b
            is_best = best_ctx == ctx_key
        elif technique == tech_b:
            ctx_key = f"B{context_idx}"
            opponent = tech_a
            is_best = best_ctx == ctx_key
        else:
            continue

        ctx_data = context_analysis.get(ctx_key, {})
        if ctx_data:
            verdicts.append({
                "opponent": get_very_short_name(opponent),
                "verdict": ctx_data.get("verdict", "?"),
                "contribution": ctx_data.get("contribution", "?"),
                "key_quote": ctx_data.get("key_quote", ""),
                "is_best": is_best
            })

    return verdicts


def get_pairwise_wins(evaluations: Dict, question_id: int, technique: str) -> Tuple[int, int]:
    """Get (wins, total) for a technique on this question."""
    wins = 0
    total = 0
    for key, eval_result in evaluations.items():
        if eval_result.get("question_id") == question_id:
            tech_a = eval_result.get("technique_a")
            tech_b = eval_result.get("technique_b")
            if technique in [tech_a, tech_b]:
                total += 1
                if eval_result.get("winner") == technique:
                    wins += 1
    return wins, total


def get_pairwise_reasonings(evaluations: Dict, question_id: int) -> List[Dict]:
    """Get all pairwise comparison reasonings for a question."""
    reasonings = []
    for key, eval_result in evaluations.items():
        if eval_result.get("question_id") == question_id:
            reasonings.append({
                "tech_a": get_very_short_name(eval_result.get("technique_a", "")),
                "tech_b": get_very_short_name(eval_result.get("technique_b", "")),
                "winner": get_very_short_name(eval_result.get("winner", "")),
                "reasoning": eval_result.get("reasoning", "")
            })
    return reasonings


def render_technique_header(technique: str, rank: int, wins: int, total: int):
    """Render technique header with rank badge and colored background."""
    short_name = get_short_name(technique)

    if rank == 1:
        with st.container():
            col1, col2 = st.columns([3, 1])
            with col1:
                st.success(f"**{short_name}**")
            with col2:
                st.success("**WINNER**")
        st.caption(f"{wins}/{total} pairs won")
    elif rank == 2:
        st.warning(f"**{short_name}**")
        st.caption(f"{wins}/{total} pairs won")
    else:
        st.info(f"**{short_name}**")
        st.caption(f"{wins}/{total} pairs won")


def render_answer(rag_results: Dict, technique: str, question_id: int):
    """Render the generated answer for a technique."""
    answer = ""
    if rag_results.get(technique):
        for r in rag_results[technique].get("results", []):
            if r.get("question_id") == question_id:
                answer = r.get("generated_answer", "")
                break

    with st.container(height=250, border=True):
        st.markdown(answer if answer else "_No answer_")


def render_verdict_tag(verdict: Dict):
    """Render a single verdict as a clean tag."""
    v = verdict["verdict"]
    c = verdict["contribution"]
    opp = verdict["opponent"]
    is_best = verdict["is_best"]

    # Build label
    v_label = "USEFUL" if v == "USEFUL" else "NOT USEFUL"
    c_label = c if c in ["DIRECT", "SUPPORTING", "TANGENTIAL"] else ""

    # Color based on verdict
    if v == "USEFUL":
        if c == "DIRECT":
            color = "green"
        else:
            color = "blue"
    else:
        color = "red"

    # Render
    tag_text = f"vs {opp}: {v_label}"
    if c_label:
        tag_text += f" / {c_label}"
    if is_best:
        tag_text += " ★BEST"

    if color == "green":
        st.success(tag_text)
    elif color == "blue":
        st.info(tag_text)
    else:
        st.error(tag_text)


def render_context(
    technique: str,
    context_idx: int,
    rag_results: Dict,
    evaluations: Dict,
    question_id: int
):
    """Render a single context with all its verdict tags."""
    # Get content from RAG results
    content = ""
    file_name = "unknown"
    score = 0

    if rag_results.get(technique):
        for r in rag_results[technique].get("results", []):
            if r.get("question_id") == question_id:
                contexts = r.get("retrieved_contexts", [])
                if context_idx <= len(contexts):
                    ctx = contexts[context_idx - 1]
                    content = ctx.get("content", "")
                    file_name = Path(ctx.get("metadata", {}).get("file_path", "unknown")).name
                    score = ctx.get("score", 0)
                break

    # Get all verdicts from pairwise evaluations
    verdicts = get_context_verdicts(evaluations, question_id, technique, context_idx)

    with st.container(border=True):
        # File header
        score_str = f"{score:.3f}" if isinstance(score, float) else str(score)
        st.markdown(f"**{file_name}** | `{score_str}`")

        # Verdict tags - one per row for clarity
        if verdicts:
            for v in verdicts:
                render_verdict_tag(v)

            # Key quote - the excerpt the judge identified as relevant
            for v in verdicts:
                if v["key_quote"]:
                    st.caption("Key excerpt:")
                    st.markdown(f"*\"{v['key_quote']}\"*")
                    break

        # Content expander
        with st.expander("View content"):
            st.text(content[:2000] + "..." if len(content) > 2000 else content)


def render_legend():
    """Render legend explaining the verdict tags."""
    st.markdown("---")
    st.markdown("**Legend**")

    st.markdown("**Verdict**")
    st.caption("USEFUL = Helps answer the question")
    st.caption("NOT USEFUL = Does not help")

    st.markdown("**Contribution**")
    st.caption("DIRECT = Directly answers")
    st.caption("SUPPORTING = Background info")
    st.caption("TANGENTIAL = Related but unhelpful")

    st.markdown("**Special**")
    st.caption("★BEST = Best context in that pair")


def main():
    st.title("Pairwise Retrieval Evaluation")

    # Sidebar
    with st.sidebar:
        st.header("Load Evaluation")

        if not EVALUATIONS_DIR.exists():
            st.error("No evaluations directory found")
            return

        eval_files = list(EVALUATIONS_DIR.glob("pairwise_retrieval_eval_*.json"))
        if not eval_files:
            st.error("No evaluation files found")
            st.info("Run 04_pairwise_retrieval_eval.py first")
            return

        eval_file_names = [f.name for f in sorted(eval_files, reverse=True)]
        selected_file = st.selectbox("Evaluation file:", eval_file_names, label_visibility="collapsed")

        if st.button("Load", type="primary", use_container_width=True):
            st.session_state.eval_data = load_evaluation_file(str(EVALUATIONS_DIR / selected_file))
            st.session_state.current_question_idx = 0
            st.rerun()

        # Overall summary
        if 'eval_data' in st.session_state:
            st.markdown("---")
            eval_data = st.session_state.eval_data
            techniques = eval_data.get("techniques", [])
            win_counts = eval_data.get("win_counts", {})

            st.caption(f"Model: {eval_data.get('model', '?')}")
            st.caption(f"Questions: {eval_data.get('questions_evaluated', 0)}")

            st.markdown("---")
            st.markdown("**Overall Results**")
            sorted_techs = sorted(techniques, key=lambda t: win_counts.get(t, 0), reverse=True)
            for idx, tech in enumerate(sorted_techs):
                wins = win_counts.get(tech, 0)
                short = get_short_name(tech)
                if idx == 0:
                    st.success(f"**{short}**: {wins} wins")
                else:
                    st.caption(f"{short}: {wins} wins")

            # Legend
            render_legend()

    # Main content
    if 'eval_data' not in st.session_state:
        st.info("Load an evaluation file from the sidebar to begin.")

        st.markdown("---")
        st.markdown("### Pairwise Retrieval Evaluation")
        st.markdown("""
**Why Pairwise?**

Evaluating retrieval techniques in isolation tends to rate everything as "good enough."
Pairwise comparison forces a direct choice: given the same question, which technique
retrieved more useful context?

**How It Works**

For each question, techniques are compared head-to-head. An LLM judge sees the
retrieved contexts from both techniques and evaluates each context:

- **Verdict**: USEFUL or NOT USEFUL for answering the question
- **Contribution Type**:
  - DIRECT: Contains information that directly answers the question
  - SUPPORTING: Provides helpful background or context
  - TANGENTIAL: Related topic but not useful for this question

- **Best Single Context**: Which individual context was most helpful across the pair

**Reading the Results**

Each context displays verdict tags showing how it was judged in each pairwise comparison.
For example, `vs Metadata: USEFUL / DIRECT` means when compared against the Metadata
Filtering technique, this context was judged USEFUL with a DIRECT contribution.

The technique that retrieves more useful contexts (especially in top positions)
and more direct answers wins the pair.
        """)
        return

    eval_data = st.session_state.eval_data
    techniques = eval_data.get("techniques", [])
    evaluations = eval_data.get("evaluations", {})
    num_questions = eval_data.get("questions_evaluated", 0)
    source_files = eval_data.get("source_files", {})

    # Load RAG results
    rag_results = {}
    for tech in techniques:
        file_path = source_files.get(tech)
        if file_path:
            rag_results[tech] = load_rag_results(file_path)

    if 'current_question_idx' not in st.session_state:
        st.session_state.current_question_idx = 0

    # Navigation
    nav1, nav2, nav3 = st.columns([1, 3, 1])
    with nav1:
        if st.button("Prev", disabled=st.session_state.current_question_idx == 0, use_container_width=True):
            st.session_state.current_question_idx -= 1
            st.rerun()
    with nav2:
        st.markdown(f"<h4 style='text-align:center;'>Question {st.session_state.current_question_idx + 1} of {num_questions}</h4>", unsafe_allow_html=True)
    with nav3:
        if st.button("Next", disabled=st.session_state.current_question_idx >= num_questions - 1, use_container_width=True):
            st.session_state.current_question_idx += 1
            st.rerun()

    q_idx = st.session_state.current_question_idx

    # Question text
    question_text = ""
    first_rag = rag_results.get(techniques[0]) if techniques else None
    if first_rag:
        for r in first_rag.get("results", []):
            if r.get("question_id") == q_idx:
                question_text = r.get("user_input") or r.get("question", "")
                break

    st.markdown(f"### {question_text}")
    st.markdown("---")

    # Get ranks for this question
    ranks = get_technique_rank(evaluations, q_idx, techniques)

    # === 3-COLUMN VIEW: HEADERS ===
    cols = st.columns(len(techniques))
    for idx, tech in enumerate(techniques):
        with cols[idx]:
            wins, total = get_pairwise_wins(evaluations, q_idx, tech)
            render_technique_header(tech, ranks[tech], wins, total)

    # === JUDGE REASONING (expandable) ===
    reasonings = get_pairwise_reasonings(evaluations, q_idx)
    if reasonings:
        with st.expander("View judge reasoning for each matchup"):
            for r in reasonings:
                winner_text = f"**{r['winner']}** wins"
                st.markdown(f"**{r['tech_a']}** vs **{r['tech_b']}** → {winner_text}")
                st.caption(r['reasoning'])
                st.markdown("")

    st.markdown("---")

    # === 3-COLUMN VIEW: ANSWERS ===
    st.markdown("**Generated Answers**")
    cols = st.columns(len(techniques))
    for idx, tech in enumerate(techniques):
        with cols[idx]:
            render_answer(rag_results, tech, q_idx)

    st.markdown("---")

    # Retrieved Contexts
    st.markdown("**Retrieved Contexts**")

    # Render all 10 contexts in 3-column view
    for ctx_idx in range(1, 11):
        st.markdown(f"**Position {ctx_idx}**")
        cols = st.columns(len(techniques))
        for idx, tech in enumerate(techniques):
            with cols[idx]:
                render_context(tech, ctx_idx, rag_results, evaluations, q_idx)
        st.markdown("---")


if __name__ == "__main__":
    main()
