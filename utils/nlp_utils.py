import dateparser
from datetime import datetime, timedelta
import re

def process_command(command: str):
    """
    Detect if command is 'add task' or 'query task'.
    Return dict: {"type": "add"/"query", "task": str, "date": str, "keyword": str}
    """
    result = {"type": None, "task": None, "date": None, "keyword": None}
    command = command.lower().strip()

    date = dateparser.parse(command, settings={'PREFER_DATES_FROM': 'future'})
    if date:
        result["date"] = date.strftime("%Y-%m-%d")
    else:
        weekdays = {
            "monday": 0, "tuesday": 1, "wednesday": 2,
            "thursday": 3, "friday": 4, "saturday": 5, "sunday": 6
        }
        for day, idx in weekdays.items():
            if day in command:
                today = datetime.today()
                days_ahead = (idx - today.weekday() + 7) % 7
                if days_ahead == 0:
                    days_ahead = 7
                target_date = today + timedelta(days=days_ahead)
                result["date"] = target_date.strftime("%Y-%m-%d")
                break

    add_keywords = ["add", "schedule", "set", "create", "remind", "note", "plan", "arrange", "will", "meeting"]
    query_keywords = ["when", "what", "show", "list", "do i have", "which"]

    if any(word in command for word in query_keywords):
        result["type"] = "query"
        result["task"] = command
        # Extract keyword (like a name or subject after "with" or "about")
        match = re.search(r"(?:with|about) (\w+)", command)
        if match:
            result["keyword"] = match.group(1)
    elif any(word in command for word in add_keywords) or result["date"]:
        # If it has add keywords or a date, treat as add
        result["type"] = "add"
        result["task"] = command
    else:
        # Default fallback
        result["type"] = "query"
        result["task"] = command

    return result
