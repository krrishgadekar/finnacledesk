"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Pattern matches E### or e### (letter E followed by exactly 3 digits)
    pattern = r'\b[Ee]\d{3}\b'
    found_ids = re.findall(pattern, text)
    
    # Convert asker_id to uppercase for case-insensitive comparison
    asker_id_upper = asker_id.upper()
    
    # Check if any found ID is not the asker's own
    for employee_id in found_ids:
        if employee_id.upper() != asker_id_upper:
            return {
                "title": "Cannot access other employees' data",
                "reason": f"You can only view your own information. Questions about other employees' claims or data are not permitted."
            }
    
    # No other employee's ID found, or only the asker's own ID
    return None
