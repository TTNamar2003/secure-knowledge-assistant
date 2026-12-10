TEAM_ACCESS = {
    "hr": ["hr", "all"],
    "finance": ["finance", "all"],
    "general": ["all"]
}
def allowed_teams(employee_team) -> list:
    if (employee_team not in TEAM_ACCESS):
        raise ValueError("Invalid employee team")

    return TEAM_ACCESS[employee_team]