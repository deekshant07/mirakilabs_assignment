
"""
Pairwise Retrieval Quality Evaluation
==============================================

Comparative evaluation for RETRIEVAL QUALITY using pairwise comparisons.
Solves the "isolation blindness" problem by showing contexts from BOTH
techniques together, enabling relative judgment.

Architecture:
- 3 pairwise calls per question: A vs B, B vs C, A vs C
- Each call sees: Question + 20 contexts (10 from each technique)
- LLM evaluates all contexts WITH relative awareness
- Winner determined per pair, then aggregated

Total calls: 3 pairs × 8 questions = 24 calls

Usage:
    python 05_evaluate_retrieval.py chunking_*.json technique1a_*.json technique1b_*.json
"""

import os
import sys
import re
import argparse
import json
import time
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Tuple
from dotenv import load_dotenv
from itertools import combinations

from haystack_integrations.components.generators.google_genai import GoogleGenAIChatGenerator
from haystack.dataclasses import ChatMessage

# Path resolution
SCRIPT_DIR = Path(__file__).resolve().parent
RETRIEVAL_DIR = SCRIPT_DIR.parent
PROJECT_ROOT = RETRIEVAL_DIR.parent

DEFAULT_MODEL = "gemini-2.5-flash"


def load_environment():
    """Load environment variables from project root."""
    env_path = PROJECT_ROOT / ".env"
    load_dotenv(env_path)
    if not os.getenv("GOOGLE_API_KEY"):
        raise ValueError("Missing required environment variable: GOOGLE_API_KEY")


def load_rag_results_from_file(file_path: str) -> Tuple[str, str, Dict]:
    """Load RAG results from a file and extract technique name.

    Returns:
        Tuple of (technique_name, resolved_file_path, data)
    """
    file_path_obj = Path(file_path)

    if file_path_obj.exists():
        pass
    elif (RETRIEVAL_DIR / "rag_results" / file_path).exists():
        file_path_obj = RETRIEVAL_DIR / "rag_results" / file_path
    else:
        raise FileNotFoundError(f"File not found: {file_path}")

    with open(file_path_obj, 'r') as f:
        data = json.load(f)

    technique_name = data.get("technique", file_path_obj.stem)
    resolved_path = str(file_path_obj.resolve())
    return technique_name, resolved_path, data


def get_question_text(question_data: Dict) -> str:
    """Extract question text from question data."""
    return question_data.get("user_input") or question_data.get("question", "")


def sanitize_for_json(text: str) -> str:
    """
    Sanitize text to prevent JSON parsing issues in LLM output.

    The LLM copies key_quotes from contexts into its JSON output.
    Problematic characters cause malformed JSON responses.
    """
    # Remove zero-width characters
    text = text.replace('\u200b', '')  # Zero-width space
    text = text.replace('\u200c', '')  # Zero-width non-joiner
    text = text.replace('\u200d', '')  # Zero-width joiner
    text = text.replace('\ufeff', '')  # BOM

    # Replace problematic quote characters with standard ones
    text = text.replace('"', '"').replace('"', '"')  # Smart quotes
    text = text.replace(''', "'").replace(''', "'")  # Smart apostrophes

    # Escape backslashes that aren't already escape sequences
    # This prevents \n in content from being interpreted as actual newlines
    # when the LLM copies them into key_quote

    return text


def repair_json(text: str) -> str:
    """
    Attempt to repair common JSON issues from LLM output.
    """
    # Remove any text before the first {
    start = text.find('{')
    if start > 0:
        text = text[start:]

    # Remove any text after the last }
    end = text.rfind('}')
    if end >= 0 and end < len(text) - 1:
        text = text[:end + 1]

    # Fix trailing commas before } or ]
    text = re.sub(r',(\s*[}\]])', r'\1', text)

    # Fix missing commas between objects (common LLM error)
    text = re.sub(r'"\s*\n\s*"([A-B]\d+)":', r'",\n"\1":', text)

    return text


def call_llm_with_retry(
    prompt: str,
    model_name: str = DEFAULT_MODEL,
    max_retries: int = 3,
    use_thinking: bool = False
) -> Dict:
    """Call LLM with retry logic for API errors."""

    generation_kwargs = {
        "temperature": 0.1,
        "response_mime_type": "application/json"
    }

    if use_thinking:
        generation_kwargs["thinking_config"] = {"thinking_budget": 10000}

    generator = GoogleGenAIChatGenerator(
        model=model_name,
        generation_kwargs=generation_kwargs
    )

    for attempt in range(max_retries):
        try:
            messages = [ChatMessage.from_user(prompt)]
            response = generator.run(messages=messages)
            response_text = response["replies"][0].text

            # Try parsing directly first
            try:
                return json.loads(response_text)
            except json.JSONDecodeError:
                # Try with repair
                repaired = repair_json(response_text)
                return json.loads(repaired)

        except json.JSONDecodeError as e:
            if attempt < max_retries - 1:
                print(f"    JSON error, retrying... ({attempt+1}/{max_retries})")
                time.sleep(2)
            else:
                print(f"    Failed to parse JSON: {e}")
                raise

        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
                if attempt < max_retries - 1:
                    retry_match = re.search(r'retry in ([\d.]+)s', error_msg)
                    wait_time = float(retry_match.group(1)) + 2 if retry_match else 60
                    print(f"    Rate limit hit, waiting {wait_time:.1f}s...")
                    time.sleep(wait_time)
                else:
                    raise
            elif "503" in error_msg or "overload" in error_msg.lower():
                if attempt < max_retries - 1:
                    wait_time = (2 ** attempt) * 5
                    print(f"    Model overloaded, waiting {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    raise
            else:
                raise


# =============================================================================
# PAIRWISE COMPARISON PROMPT
# =============================================================================

def build_pairwise_prompt(
    question_text: str,
    technique_a_name: str,
    technique_a_contexts: List[Dict],
    technique_b_name: str,
    technique_b_contexts: List[Dict]
) -> str:
    """
    Build pairwise comparison prompt.

    Shows 20 contexts (10 from each technique) side by side.
    LLM evaluates all with relative awareness and picks winner.
    """

    # Build contexts block for Technique A
    contexts_a_block = ""
    for idx, ctx in enumerate(technique_a_contexts[:10]):
        content = sanitize_for_json(ctx['content'])
        file_path = ctx.get('metadata', {}).get('file_path', 'Unknown')
        score = ctx.get('score', 0.0)

        contexts_a_block += f"""
[A{idx + 1}] (Score: {score:.3f}, File: {Path(file_path).name})
{content}

"""

    # Build contexts block for Technique B
    contexts_b_block = ""
    for idx, ctx in enumerate(technique_b_contexts[:10]):
        content = sanitize_for_json(ctx['content'])
        file_path = ctx.get('metadata', {}).get('file_path', 'Unknown')
        score = ctx.get('score', 0.0)

        contexts_b_block += f"""
[B{idx + 1}] (Score: {score:.3f}, File: {Path(file_path).name})
{content}

"""

    prompt = f"""You are comparing retrieval quality between TWO retrieval techniques.
You will see contexts from BOTH techniques and determine which retrieved better for this question.

**QUESTION:**
{question_text}

═══════════════════════════════════════════════════════════════════════════════
TECHNIQUE A: {technique_a_name}
═══════════════════════════════════════════════════════════════════════════════
{contexts_a_block}
═══════════════════════════════════════════════════════════════════════════════
TECHNIQUE B: {technique_b_name}
═══════════════════════════════════════════════════════════════════════════════
{contexts_b_block}
═══════════════════════════════════════════════════════════════════════════════

**YOUR TASK - FOLLOW THESE STEPS:**

**STEP 1: Evaluate EACH context (A1-A10, B1-B10)**

For each of the 20 contexts, determine:

- **verdict**: "U" (USEFUL) or "N" (NOT_USEFUL)
  - USEFUL: Contains information you would USE to answer the question
  - NOT_USEFUL: Would skip this when answering

- **contribution**: "D" (DIRECT) / "S" (SUPPORTING) / "T" (TANGENTIAL) / "X" (NONE)
  - DIRECT: Directly answers the question (exact code, definition, steps needed)
  - SUPPORTING: Helpful background but doesn't directly answer
  - TANGENTIAL: Related topic but doesn't help THIS question
  - NONE: Irrelevant to this question

- **key_quote**: Copy 5-10 words from the context that justify your verdict
  (This forces you to actually read each context - cannot be skipped)

**STEP 2: Compare the techniques**

After evaluating all 20 contexts:
- Count USEFUL contexts for each technique (especially in top positions 1-3)
- Count DIRECT contributions for each technique
- Note which technique found contexts that BETTER answer the question
- Consider: Does one technique have a "killer" context the other missed?

**STEP 3: Pick the winner**

Which technique retrieved better FOR THIS SPECIFIC QUESTION?
- Winner must have found more USEFUL contexts, especially DIRECT ones at top positions
- If close, the technique with better top-3 contexts wins

═══════════════════════════════════════════════════════════════════════════════

**OUTPUT FORMAT (JSON only):**

{{
  "context_analysis": {{
    "A1": {{"verdict": "USEFUL/NOT_USEFUL", "contribution": "DIRECT/SUPPORTING/TANGENTIAL/NONE", "key_quote": "<5-15 words from context>"}},
    "A2": {{"verdict": "USEFUL/NOT_USEFUL", "contribution": "DIRECT/SUPPORTING/TANGENTIAL/NONE", "key_quote": "<5-15 words from context>"}},
    "A3": {{"verdict": "USEFUL/NOT_USEFUL", "contribution": "DIRECT/SUPPORTING/TANGENTIAL/NONE", "key_quote": "<5-15 words from context>"}},
    "A4": {{"verdict": "USEFUL/NOT_USEFUL", "contribution": "DIRECT/SUPPORTING/TANGENTIAL/NONE", "key_quote": "<5-15 words from context>"}},
    "A5": {{"verdict": "USEFUL/NOT_USEFUL", "contribution": "DIRECT/SUPPORTING/TANGENTIAL/NONE", "key_quote": "<5-15 words from context>"}},
    "A6": {{"verdict": "USEFUL/NOT_USEFUL", "contribution": "DIRECT/SUPPORTING/TANGENTIAL/NONE", "key_quote": "<5-15 words from context>"}},
    "A7": {{"verdict": "USEFUL/NOT_USEFUL", "contribution": "DIRECT/SUPPORTING/TANGENTIAL/NONE", "key_quote": "<5-15 words from context>"}},
    "A8": {{"verdict": "USEFUL/NOT_USEFUL", "contribution": "DIRECT/SUPPORTING/TANGENTIAL/NONE", "key_quote": "<5-15 words from context>"}},
    "A9": {{"verdict": "USEFUL/NOT_USEFUL", "contribution": "DIRECT/SUPPORTING/TANGENTIAL/NONE", "key_quote": "<5-15 words from context>"}},
    "A10": {{"verdict": "USEFUL/NOT_USEFUL", "contribution": "DIRECT/SUPPORTING/TANGENTIAL/NONE", "key_quote": "<5-15 words from context>"}},
    "B1": {{"verdict": "USEFUL/NOT_USEFUL", "contribution": "DIRECT/SUPPORTING/TANGENTIAL/NONE", "key_quote": "<5-15 words from context>"}},
    "B2": {{"verdict": "USEFUL/NOT_USEFUL", "contribution": "DIRECT/SUPPORTING/TANGENTIAL/NONE", "key_quote": "<5-15 words from context>"}},
    "B3": {{"verdict": "USEFUL/NOT_USEFUL", "contribution": "DIRECT/SUPPORTING/TANGENTIAL/NONE", "key_quote": "<5-15 words from context>"}},
    "B4": {{"verdict": "USEFUL/NOT_USEFUL", "contribution": "DIRECT/SUPPORTING/TANGENTIAL/NONE", "key_quote": "<5-15 words from context>"}},
    "B5": {{"verdict": "USEFUL/NOT_USEFUL", "contribution": "DIRECT/SUPPORTING/TANGENTIAL/NONE", "key_quote": "<5-15 words from context>"}},
    "B6": {{"verdict": "USEFUL/NOT_USEFUL", "contribution": "DIRECT/SUPPORTING/TANGENTIAL/NONE", "key_quote": "<5-15 words from context>"}},
    "B7": {{"verdict": "USEFUL/NOT_USEFUL", "contribution": "DIRECT/SUPPORTING/TANGENTIAL/NONE", "key_quote": "<5-15 words from context>"}},
    "B8": {{"verdict": "USEFUL/NOT_USEFUL", "contribution": "DIRECT/SUPPORTING/TANGENTIAL/NONE", "key_quote": "<5-15 words from context>"}},
    "B9": {{"verdict": "USEFUL/NOT_USEFUL", "contribution": "DIRECT/SUPPORTING/TANGENTIAL/NONE", "key_quote": "<5-15 words from context>"}},
    "B10": {{"verdict": "USEFUL/NOT_USEFUL", "contribution": "DIRECT/SUPPORTING/TANGENTIAL/NONE", "key_quote": "<5-15 words from context>"}}
  }},
  "comparison": {{
    "A_useful_top3": <0-3>,
    "B_useful_top3": <0-3>,
    "A_direct_count": <0-10>,
    "B_direct_count": <0-10>,
    "A_useful_total": <0-10>,
    "B_useful_total": <0-10>,
    "best_single_context": "<A1-A10 or B1-B10: which single context best answers the question>"
  }},
  "winner_code": "A" or "B",
  "reasoning": "<2-3 sentences: WHY this technique retrieved better for this question>"
}}

**CRITICAL RULES:**
- You MUST provide verdicts for ALL 20 contexts (A1-A10, B1-B10)
- key_quote MUST be actual text from the context (proves you read it)
- "Related to topic" is NOT enough for USEFUL - must help ANSWER the question
- DIRECT means: developer could use THIS context to answer the question
- Be STRICT - retrieval quality depends on honest assessment
"""
    return prompt


# =============================================================================
# MAIN EVALUATION FLOW
# =============================================================================

def run_pairwise_evaluation(
    result_files: List[str],
    output_file: str = None,
    model_name: str = DEFAULT_MODEL,
    use_thinking: bool = True
):
    """Run pairwise retrieval evaluation across all techniques."""

    load_environment()

    print("=" * 70)
    print(" PAIRWISE RETRIEVAL EVALUATION")
    print("=" * 70)
    print(f"Model: {model_name}")
    print(f"Thinking: {'enabled (10k budget)' if use_thinking else 'disabled'}")
    print(f"Anti-skimming: key_quote extraction (forces reading)")
    print()

    # Load all technique results
    print("Loading RAG results...")
    all_techniques_results = {}
    technique_names = []
    source_files = {}  # technique_name -> resolved file path

    for file_path in result_files:
        try:
            technique_name, resolved_path, results = load_rag_results_from_file(file_path)
            all_techniques_results[technique_name] = results
            technique_names.append(technique_name)
            source_files[technique_name] = resolved_path
            print(f"  {technique_name}: {len(results['results'])} questions")
        except (FileNotFoundError, ValueError) as e:
            print(f"  Error loading {file_path}: {e}")
            return

    if len(technique_names) < 2:
        print("Error: Need at least 2 techniques for pairwise comparison")
        return

    print(f"\nComparing {len(technique_names)} techniques:")
    for name in technique_names:
        print(f"   - {name}")

    # Generate all pairs
    pairs = list(combinations(range(len(technique_names)), 2))
    print(f"\nPairwise matchups: {len(pairs)}")
    for i, j in pairs:
        print(f"   - {technique_names[i]} vs {technique_names[j]}")

    # Get questions from first technique
    first_technique = list(all_techniques_results.values())[0]
    questions = first_technique["results"]
    num_questions = len(questions)

    total_calls = len(pairs) * num_questions
    print(f"\nTotal LLM calls: {total_calls} ({len(pairs)} pairs × {num_questions} questions)")
    print("=" * 70)

    # Setup output
    eval_dir = RETRIEVAL_DIR / "evaluations"
    eval_dir.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    all_evaluations = {}

    # Track wins for final tally
    wins = {t: 0 for t in technique_names}

    # Track per-question rankings for final tally
    question_rankings = []

    # Evaluate each question
    for q_idx, question in enumerate(questions):
        question_id = question["question_id"]
        question_text = get_question_text(question)

        print(f"\n{'=' * 70}")
        print(f"[Question {q_idx + 1}/{num_questions}] {question_text[:60]}...")
        print("=" * 70)

        # Track wins for this question only
        question_wins = {t: 0 for t in technique_names}

        # Run all pairwise comparisons for this question
        for pair_idx, (i, j) in enumerate(pairs):
            tech_a = technique_names[i]
            tech_b = technique_names[j]

            print(f"\n  {tech_a} vs {tech_b}:")
            print(f"    Analyzing{' (with thinking)' if use_thinking else ''}...")

            # Get contexts for both techniques
            contexts_a = None
            contexts_b = None

            for result in all_techniques_results[tech_a]["results"]:
                if result["question_id"] == question_id:
                    contexts_a = result["retrieved_contexts"]
                    break

            for result in all_techniques_results[tech_b]["results"]:
                if result["question_id"] == question_id:
                    contexts_b = result["retrieved_contexts"]
                    break

            if not contexts_a or not contexts_b:
                print(f"    Warning: Missing contexts for comparison")
                continue

            # Build and run pairwise prompt
            try:
                prompt = build_pairwise_prompt(
                    question_text,
                    tech_a, contexts_a,
                    tech_b, contexts_b
                )

                eval_result = call_llm_with_retry(prompt, model_name=model_name, use_thinking=use_thinking)

                # Track winner
                winner_code = eval_result.get("winner_code", "").upper()
                comparison = eval_result.get("comparison", {})
                reasoning = eval_result.get("reasoning", "")

                if winner_code == "A":
                    winner_name = tech_a
                    wins[tech_a] += 1
                    question_wins[tech_a] += 1
                elif winner_code == "B":
                    winner_name = tech_b
                    wins[tech_b] += 1
                    question_wins[tech_b] += 1
                else:
                    winner_name = "unclear"

                print(f"    Winner: {winner_name}")
                print(f"    {tech_a}: {comparison.get('A_useful_top3', '?')}/3 top, {comparison.get('A_direct_count', '?')} direct")
                print(f"    {tech_b}: {comparison.get('B_useful_top3', '?')}/3 top, {comparison.get('B_direct_count', '?')} direct")
                print(f"    Reason: {reasoning[:70]}...")

                # Store result (flat structure matching existing evals)
                eval_key = f"q{question_id}_{tech_a}_vs_{tech_b}"
                all_evaluations[eval_key] = {
                    "question_id": question_id,
                    "technique_a": tech_a,
                    "technique_b": tech_b,
                    "winner": winner_name,
                    "winner_code": winner_code,
                    "comparison": comparison,
                    "context_analysis": eval_result.get("context_analysis", {}),
                    "reasoning": reasoning
                }

            except Exception as e:
                print(f"    Error: {str(e)}")

        # Calculate per-question ranking
        sorted_by_wins = sorted(technique_names, key=lambda t: question_wins[t], reverse=True)
        ranking = {f"{i+1}st" if i == 0 else f"{i+1}nd" if i == 1 else f"{i+1}rd": sorted_by_wins[i]
                   for i in range(len(sorted_by_wins))}
        question_rankings.append({"ranking": ranking, "wins": question_wins.copy()})

        print(f"\n  Question {q_idx + 1} ranking: {ranking}")
        print(f"  Wins: {question_wins}")

    # Save results
    if output_file:
        final_path = eval_dir / output_file
    else:
        final_path = eval_dir / f"pairwise_retrieval_eval_{timestamp}.json"

    output_data = {
        "evaluation_type": "pairwise_retrieval",
        "model": model_name,
        "techniques": technique_names,
        "source_files": source_files,
        "pairs_compared": [[technique_names[i], technique_names[j]] for i, j in pairs],
        "questions_evaluated": num_questions,
        "generated_at": datetime.now().isoformat(),
        "evaluations": all_evaluations,
        "win_counts": wins
    }

    with open(final_path, 'w') as f:
        json.dump(output_data, f, indent=2)

    # ==========================================================================
    # FINAL TALLY CALCULATION
    # ==========================================================================

    print("\n" + "=" * 70)
    print("FINAL RETRIEVAL TALLY")
    print("=" * 70)

    # Calculate 1st/2nd/3rd place counts from question_rankings
    ordinals = ["1st", "2nd", "3rd"][:len(technique_names)]
    place_tally = {t: {o: 0 for o in ordinals} for t in technique_names}

    for q_ranking in question_rankings:
        ranking = q_ranking["ranking"]
        for place, tech in ranking.items():
            if place in place_tally.get(tech, {}):
                place_tally[tech][place] += 1

    # Point values: 3 for 1st, 2 for 2nd, 1 for 3rd
    point_values = {"1st": 3, "2nd": 2, "3rd": 1}

    print("\nPer-question rankings:")
    for tech in technique_names:
        tally = place_tally[tech]
        pts = sum(tally.get(o, 0) * point_values.get(o, 0) for o in ordinals)
        tally_str = " | ".join([f"{o}: {tally.get(o, 0)}x" for o in ordinals])
        print(f"\n  {tech}:")
        print(f"    {tally_str}")
        print(f"    Total pairwise wins: {wins[tech]}")
        print(f"    Points: {pts}")

    # Determine winner by points, then by 1st places, then by pairwise wins
    def score_key(t):
        pts = sum(place_tally[t].get(o, 0) * point_values.get(o, 0) for o in ordinals)
        firsts = place_tally[t].get("1st", 0)
        return (pts, firsts, wins[t])

    sorted_techniques = sorted(technique_names, key=score_key, reverse=True)
    winner = sorted_techniques[0]
    winner_pts = sum(place_tally[winner].get(o, 0) * point_values.get(o, 0) for o in ordinals)
    winner_firsts = place_tally[winner].get("1st", 0)

    print("\n" + "=" * 70)
    print(f"RETRIEVAL WINNER: {winner}")
    print(f"  Points: {winner_pts}")
    print(f"  1st places: {winner_firsts}/{num_questions}")
    print(f"  Total pairwise wins: {wins[winner]}")
    print("=" * 70)

    print(f"\nSaved to: {final_path}")

    # Per-question breakdown
    print("\n" + "-" * 70)
    print("PER-QUESTION BREAKDOWN:")
    print("-" * 70)

    for q_idx, q_ranking in enumerate(question_rankings):
        ranking = q_ranking["ranking"]
        q_wins = q_ranking["wins"]

        # Build ranking string: "1st > 2nd > 3rd"
        ranking_list = [ranking.get(o, "?") for o in ordinals]
        ranking_str = " > ".join(ranking_list)

        print(f"\nQ{q_idx + 1}: {ranking_str}")
        print(f"     Wins: {q_wins}")

    print("\n" + "=" * 70)


def main():
    """Main function."""
    parser = argparse.ArgumentParser(
        description="Pairwise retrieval quality evaluation"
    )

    parser.add_argument(
        "result_files",
        nargs="+",
        help="RAG result files to compare (need at least 2)"
    )

    parser.add_argument(
        "--output",
        type=str,
        help="Output filename"
    )

    parser.add_argument(
        "--model",
        type=str,
        default=DEFAULT_MODEL,
        help=f"Gemini model to use (default: {DEFAULT_MODEL})"
    )

    parser.add_argument(
        "--thinking",
        action="store_true",
        default=True,
        help="Enable thinking budget for deeper reasoning (default: True)"
    )

    parser.add_argument(
        "--no-thinking",
        action="store_true",
        help="Disable thinking budget"
    )

    args = parser.parse_args()

    # Handle thinking flag
    use_thinking = args.thinking and not args.no_thinking

    try:
        run_pairwise_evaluation(
            result_files=args.result_files,
            output_file=args.output,
            model_name=args.model,
            use_thinking=use_thinking
        )
    except Exception as e:
        print(f"\nError: {str(e)}")
        import traceback
        traceback.print_exc()
        exit(1)


if __name__ == "__main__":
    main()
