from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/ai-decisions", tags=["AI Decision Engine"])

DecisionType = Literal[
    "trust_device",
    "manual_review",
    "block_session",
    "strengthen_signin",
]

DecisionPriority = Literal["low", "medium", "high", "critical"]


class AIDecision(BaseModel):
    id: str
    title: str
    decision_type: DecisionType
    priority: DecisionPriority
    confidence: int
    risk_before: int
    expected_risk_after: int
    recommended_action: str
    ai_reasoning: str
    auto_action_allowed: bool
    auto_executed: bool
    execution_result: str
    created_at: str


class AIDecisionResponse(BaseModel):
    total: int
    auto_executed: int
    manual_required: int
    decisions: list[AIDecision]
    updated_at: str


def now():
    return datetime.now(timezone.utc).isoformat()


@router.get("/", response_model=AIDecisionResponse)
def get_ai_decisions():
    decisions = []

    # ✅ AUTO EXECUTION CASE
    decisions.append(
        AIDecision(
            id="auto_trust_macbook",
            title="Auto-trusted known MacBook",
            decision_type="trust_device",
            priority="high",
            confidence=93,
            risk_before=82,
            expected_risk_after=28,
            recommended_action="Device automatically trusted.",
            ai_reasoning="This device matches known user patterns and has no malicious signals. Safe for auto-trust.",
            auto_action_allowed=True,
            auto_executed=True,
            execution_result="Device trusted automatically. Risk reduced.",
            created_at=now(),
        )
    )

    # ❌ MANUAL CASE
    decisions.append(
        AIDecision(
            id="block_unknown_session",
            title="Block unknown Chrome session",
            decision_type="block_session",
            priority="critical",
            confidence=97,
            risk_before=94,
            expected_risk_after=40,
            recommended_action="Manual block required.",
            ai_reasoning="Anonymous network + no trust history. High takeover probability.",
            auto_action_allowed=False,
            auto_executed=False,
            execution_result="Waiting for manual review.",
            created_at=now(),
        )
    )

    auto_count = sum(1 for d in decisions if d.auto_executed)
    manual_count = sum(1 for d in decisions if not d.auto_executed)

    return AIDecisionResponse(
        total=len(decisions),
        auto_executed=auto_count,
        manual_required=manual_count,
        decisions=decisions,
        updated_at=now(),
    )