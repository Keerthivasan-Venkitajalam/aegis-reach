"""
Triage scoring microservice (FR-4).
Formula: Score = w_h*H + w_v*V + w_p*P + w_t*T  (all sub-scores in [0,1])
Final score is multiplied by 100 for readability.
"""
from app.db import get_session
from app.models import Report

_HAZARD_KEYWORDS: dict[str, float] = {
    "poison": 0.9,
    "cholera": 0.9,
    "unsafe": 0.7,
    "flood": 0.8,
    "earthquake": 0.9,
    "tsunami": 0.95,
    "epidemic": 0.85,
    "fire": 0.75,
    "explosion": 0.9,
    "contamination": 0.8,
}

_HIGH_VULNERABILITY_PLACES = {"flevoland", "dronten", "lelystad", "almere"}


def compute_triage(report_id: int, weights: dict | None = None):
    """Return the updated Report, or None if not found."""
    if weights is None:
        weights = {"w_h": 0.4, "w_v": 0.3, "w_p": 0.2, "w_t": 0.1}

    with get_session() as session:
        report = session.get(Report, report_id)
        if not report:
            return None

        content = (report.content or "").lower()

        # H — hazard severity from keyword matching
        H = 0.0
        for kw, val in _HAZARD_KEYWORDS.items():
            if kw in content:
                H = max(H, val)

        # V — velocity: use live social-signal velocity if available,
        #     else fall back to a deterministic content hash (mock)
        if report.velocity > 0:
            V = report.velocity
        else:
            V = (sum(ord(c) for c in content) % 100) / 100.0

        # P — physical vulnerability by place
        place = (report.place or "").lower()
        P = 0.5
        for high_risk in _HIGH_VULNERABILITY_PLACES:
            if high_risk in place:
                P = 0.9
                break

        # T — institutional trust (lower = less trustworthy = higher risk)
        T = 0.5
        if "volunteer" in content or "government" in content:
            T = 0.4

        raw = (
            weights["w_h"] * H
            + weights["w_v"] * V
            + weights["w_p"] * P
            + weights["w_t"] * T
        )
        report.triage_score = round(raw * 100, 2)
        session.add(report)
        session.commit()
        session.refresh(report)
        return report
