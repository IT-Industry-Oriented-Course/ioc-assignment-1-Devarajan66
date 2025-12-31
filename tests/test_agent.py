from agent.agent import run_agent

def test_basic_flow():
    result = run_agent(
        "Schedule a cardiology follow-up for patient Ravi Kumar next week and check insurance eligibility.",
        dry_run=True
    )
    assert "plan" in result
