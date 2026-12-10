from src.api.auth import get_current_employee_team, API_KEYS
print("Configured teams:", list(API_KEYS.values()))

for stored_key, expected_team in API_KEYS.items():
    actual_team = get_current_employee_team(stored_key)
    assert actual_team == expected_team
    print(f"{expected_team} authentication: PASSED")