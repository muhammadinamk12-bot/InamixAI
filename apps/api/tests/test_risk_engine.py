from app.services.risk_engine import score_session


def test_high_risk_scoring():
    result = score_session(
        is_new_device=True,
        unseen_geo=True,
        impossible_travel=True,
        low_device_trust=True,
        suspicious_ip=True,
        failed_attempts=4,
        unusual_hour=True,
        recent_high_risk_events=2,
    )
    assert result['total_score'] >= 75
    assert result['recommended_action'] == 'block'
