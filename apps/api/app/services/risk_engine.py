from collections import Counter
from typing import List, Literal, Optional, Tuple

from pydantic import BaseModel, Field


RiskLevel = Literal["low", "medium", "high", "critical"]
SurfaceType = Literal[
    "email",
    "phone",
    "device",
    "dark_web",
    "document",
    "account",
    "social",
    "financial",
]


class RiskSignalInput(BaseModel):
    type: SurfaceType
    label: str = Field(..., min_length=1, max_length=120)
    value: Optional[str] = Field(default=None, max_length=255)

    is_verified: bool = False
    is_exposed: bool = False
    breach_count: int = 0
    suspicious_activity_count: int = 0
    failed_login_attempts: int = 0
    reused_across_services: bool = False
    linked_to_sensitive_account: bool = False
    has_mfa: bool = False
    recent_change_detected: bool = False
    geo_anomaly_detected: bool = False
    phishing_reports: int = 0


class PreventionAction(BaseModel):
    title: str
    description: str
    priority: Literal["now", "today", "soon"]
    category: Literal[
        "authentication",
        "exposure",
        "recovery",
        "monitoring",
        "identity_hardening",
    ]


class SignalRiskResult(BaseModel):
    type: SurfaceType
    label: str
    score: int
    level: RiskLevel
    reasons: List[str]
    recommended_actions: List[PreventionAction]


class RiskEngineRequest(BaseModel):
    user_id: Optional[str] = None
    signals: List[RiskSignalInput] = Field(default_factory=list)


class RiskEngineResponse(BaseModel):
    overall_score: int
    overall_level: RiskLevel
    summary: str
    critical_count: int
    high_count: int
    medium_count: int
    low_count: int
    signals: List[SignalRiskResult]
    top_actions: List[PreventionAction]


class RiskEngineService:
    @staticmethod
    def _clamp_score(score: int) -> int:
        return max(0, min(score, 100))

    @staticmethod
    def _score_to_level(score: int) -> RiskLevel:
        if score >= 80:
            return "critical"
        if score >= 60:
            return "high"
        if score >= 35:
            return "medium"
        return "low"

    @staticmethod
    def _base_weight_for_type(signal_type: str) -> int:
        weights = {
            "email": 20,
            "phone": 18,
            "device": 16,
            "dark_web": 28,
            "document": 26,
            "account": 24,
            "social": 15,
            "financial": 30,
        }
        return weights.get(signal_type, 10)

    @staticmethod
    def _build_actions(signal: RiskSignalInput, score: int) -> List[PreventionAction]:
        actions: List[PreventionAction] = []

        if signal.is_exposed:
            actions.append(
                PreventionAction(
                    title="Contain exposed surface",
                    description=f"Review and secure {signal.label} immediately because it appears exposed.",
                    priority="now" if score >= 60 else "today",
                    category="exposure",
                )
            )

        if not signal.has_mfa and signal.type in {"email", "account", "financial", "social"}:
            actions.append(
                PreventionAction(
                    title="Enable multi-factor authentication",
                    description=f"Turn on MFA for {signal.label} to reduce takeover risk.",
                    priority="now" if score >= 60 else "today",
                    category="authentication",
                )
            )

        if signal.failed_login_attempts > 3 or signal.geo_anomaly_detected:
            actions.append(
                PreventionAction(
                    title="Review suspicious access",
                    description=f"Investigate unusual sign-in behavior linked to {signal.label}.",
                    priority="now",
                    category="monitoring",
                )
            )

        if signal.reused_across_services:
            actions.append(
                PreventionAction(
                    title="Rotate reused credentials",
                    description=f"Replace reused secrets or passwords associated with {signal.label}.",
                    priority="today",
                    category="identity_hardening",
                )
            )

        if signal.linked_to_sensitive_account:
            actions.append(
                PreventionAction(
                    title="Harden recovery paths",
                    description=f"Secure backup email, phone, and recovery flows connected to {signal.label}.",
                    priority="today",
                    category="recovery",
                )
            )

        if signal.type == "document":
            actions.append(
                PreventionAction(
                    title="Audit shared documents",
                    description=f"Check whether identity documents tied to {signal.label} are overshared or accessible.",
                    priority="now" if score >= 60 else "soon",
                    category="exposure",
                )
            )

        if signal.type == "dark_web":
            actions.append(
                PreventionAction(
                    title="Initiate breach response",
                    description=f"Treat {signal.label} as part of a potential breach trail and rotate associated credentials.",
                    priority="now",
                    category="recovery",
                )
            )

        deduped: List[PreventionAction] = []
        seen = set()
        for action in actions:
            key = (action.title, action.category)
            if key not in seen:
                seen.add(key)
                deduped.append(action)

        return deduped[:4]

    @classmethod
    def _score_signal(cls, signal: RiskSignalInput) -> Tuple[int, List[str]]:
        score = cls._base_weight_for_type(signal.type)
        reasons: List[str] = []

        if signal.is_exposed:
            score += 25
            reasons.append("Surface appears exposed or publicly reachable.")

        if signal.breach_count > 0:
            breach_boost = min(signal.breach_count * 7, 21)
            score += breach_boost
            reasons.append(f"Found in {signal.breach_count} breach record(s).")

        if signal.suspicious_activity_count > 0:
            suspicious_boost = min(signal.suspicious_activity_count * 6, 18)
            score += suspicious_boost
            reasons.append(f"Suspicious activity detected {signal.suspicious_activity_count} time(s).")

        if signal.failed_login_attempts > 0:
            login_boost = min(signal.failed_login_attempts * 3, 12)
            score += login_boost
            reasons.append(f"{signal.failed_login_attempts} failed login attempt(s) recorded.")

        if signal.reused_across_services:
            score += 12
            reasons.append("Credential or identity surface appears reused across services.")

        if signal.linked_to_sensitive_account:
            score += 15
            reasons.append("Linked to a sensitive or high-impact account.")

        if not signal.has_mfa and signal.type in {"email", "account", "financial", "social"}:
            score += 14
            reasons.append("MFA is not enabled on an important account surface.")

        if signal.recent_change_detected:
            score += 8
            reasons.append("Recent change detected on this surface.")

        if signal.geo_anomaly_detected:
            score += 15
            reasons.append("Geographic access anomaly detected.")

        if signal.phishing_reports > 0:
            phishing_boost = min(signal.phishing_reports * 8, 16)
            score += phishing_boost
            reasons.append(f"Related phishing report count: {signal.phishing_reports}.")

        if signal.is_verified:
            score -= 5
            reasons.append("Verification lowers uncertainty slightly.")

        score = cls._clamp_score(score)
        return score, reasons

    @classmethod
    def analyze(cls, payload: RiskEngineRequest) -> RiskEngineResponse:
        signal_results: List[SignalRiskResult] = []

        for signal in payload.signals:
            score, reasons = cls._score_signal(signal)
            level = cls._score_to_level(score)
            actions = cls._build_actions(signal, score)

            signal_results.append(
                SignalRiskResult(
                    type=signal.type,
                    label=signal.label,
                    score=score,
                    level=level,
                    reasons=reasons,
                    recommended_actions=actions,
                )
            )

        if signal_results:
            weighted_total = sum(item.score for item in signal_results)
            overall_score = round(weighted_total / len(signal_results))
        else:
            overall_score = 0

        overall_level = cls._score_to_level(overall_score)
        level_counts = Counter(item.level for item in signal_results)

        all_actions: List[PreventionAction] = []
        for item in signal_results:
            all_actions.extend(item.recommended_actions)

        deduped_actions: List[PreventionAction] = []
        seen = set()
        for action in all_actions:
            key = (action.title, action.category)
            if key not in seen:
                seen.add(key)
                deduped_actions.append(action)

        deduped_actions.sort(
            key=lambda action: {"now": 0, "today": 1, "soon": 2}[action.priority]
        )

        summary = (
            f"Overall risk is {overall_level.upper()} at score {overall_score}. "
            f"Detected {level_counts.get('critical', 0)} critical, {level_counts.get('high', 0)} high, "
            f"{level_counts.get('medium', 0)} medium, and {level_counts.get('low', 0)} low-risk surfaces."
        )

        return RiskEngineResponse(
            overall_score=overall_score,
            overall_level=overall_level,
            summary=summary,
            critical_count=level_counts.get("critical", 0),
            high_count=level_counts.get("high", 0),
            medium_count=level_counts.get("medium", 0),
            low_count=level_counts.get("low", 0),
            signals=signal_results,
            top_actions=deduped_actions[:6],
        )


def classify_band(score: int) -> str:
    return RiskEngineService._score_to_level(score)


def score_session(
    *,
    is_new_device: bool = False,
    unseen_geo: bool = False,
    impossible_travel: bool = False,
    low_device_trust: bool = False,
    suspicious_ip: bool = False,
    failed_attempts: int = 0,
    unusual_hour: bool = False,
    recent_high_risk_events: int = 0,
) -> dict:
    total_score = 0
    reasons: list[str] = []

    if is_new_device:
        total_score += 18
        reasons.append("New device detected.")

    if unseen_geo:
        total_score += 15
        reasons.append("Login from unseen geography.")

    if impossible_travel:
        total_score += 25
        reasons.append("Impossible travel pattern detected.")

    if low_device_trust:
        total_score += 10
        reasons.append("Device trust level is low.")

    if suspicious_ip:
        total_score += 20
        reasons.append("Suspicious IP reputation detected.")

    if failed_attempts > 0:
        total_score += min(failed_attempts * 4, 20)
        reasons.append(f"{failed_attempts} failed attempt(s) detected.")

    if unusual_hour:
        total_score += 8
        reasons.append("Login occurred at an unusual hour.")

    if recent_high_risk_events > 0:
        total_score += min(recent_high_risk_events * 5, 15)
        reasons.append(f"{recent_high_risk_events} recent high-risk event(s) found.")

    total_score = RiskEngineService._clamp_score(total_score)
    band = RiskEngineService._score_to_level(total_score)

    if total_score >= 80:
        recommended_action = "block"
    elif total_score >= 55:
        recommended_action = "challenge"
    elif total_score >= 25:
        recommended_action = "flag"
    else:
        recommended_action = "allow"

    return {
        "total_score": total_score,
        "band": band,
        "recommended_action": recommended_action,
        "reasons": reasons,
        "signals": {
            "is_new_device": is_new_device,
            "unseen_geo": unseen_geo,
            "impossible_travel": impossible_travel,
            "low_device_trust": low_device_trust,
            "suspicious_ip": suspicious_ip,
            "failed_attempts": failed_attempts,
            "unusual_hour": unusual_hour,
            "recent_high_risk_events": recent_high_risk_events,
        },
    }