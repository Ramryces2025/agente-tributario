from app.application.use_cases.submit_feedback import calculate_reward


def test_calculate_reward_penalizes_hallucinations() -> None:
    helpful = calculate_reward(5, True, False)
    penalized = calculate_reward(5, True, True)

    assert helpful == 6.8
    assert penalized == 4.8
