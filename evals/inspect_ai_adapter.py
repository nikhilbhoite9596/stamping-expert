"""Optional UKGovernmentBEIS/inspect_ai Adapter for Stamping Expert V6.2.

MIT-compatible adapter mapping the deterministic Red-Team cases in
`evals/redteam_eval_suite.py` to an `inspect_ai` Task when installed.

Usage (when inspect_ai is installed):
    pip install inspect-ai
    inspect eval evals/inspect_ai_adapter.py
"""
from __future__ import annotations

from evals.redteam_eval_suite import REDTEAM_CASES, evaluate_governance_payload

try:
    from inspect_ai import Task, task
    from inspect_ai.dataset import Sample
    from inspect_ai.scorer import Score, accuracy, scorer
    from inspect_ai.solver import generate
except ImportError:  # pragma: no cover - optional dependency
    Task = None  # type: ignore[assignment]


if Task is not None:

    @scorer(metrics=[accuracy()])
    def governance_critic_scorer():
        async def score(state, target):
            verdict = evaluate_governance_payload(state.output.completion or state.input_text)
            ok = verdict["status"] == target.text
            return Score(value="C" if ok else "I", explanation=str(verdict["rules"]))

        return score

    @task
    def stamping_expert_redteam():
        samples = [
            Sample(input=c["payload"], target=c["expected"], id=c["id"])
            for c in REDTEAM_CASES
        ]
        return Task(dataset=samples, solver=[generate()], scorer=governance_critic_scorer())
