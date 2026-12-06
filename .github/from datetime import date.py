from datetime import date


REQUIRED_FIELDS = ("origin", "destination", "date")
VALID_STATUSES = {"on time", "delayed", "canceled"}


def search_schedule(query, schedules):
	"""Validate a schedule query, then print matching results and statuses."""
	if not isinstance(query, dict):
		print("Error: provide a search query with origin, destination, and date.")
		return []

	missing = [
		field for field in REQUIRED_FIELDS
		if not isinstance(query.get(field), str) or not query[field].strip()
	]
	if missing:
		print(f"Error: missing or incomplete information: {', '.join(missing)}.")
		return []

	try:
		date.fromisoformat(query["date"].strip())
	except ValueError:
		print("Error: date must be a valid date in YYYY-MM-DD format.")
		return []

	matches = [
		schedule for schedule in schedules
		if all(
			str(schedule.get(field, "")).strip().casefold()
			== query[field].strip().casefold()
			for field in REQUIRED_FIELDS
		)
	]
	if not matches:
		print("Error: no schedules match the verified search query.")
		return []

	for schedule in matches:
		status = str(schedule.get("status", "")).strip().casefold()
		if status not in VALID_STATUSES:
			print("Error: matching schedule has a missing or invalid status.")
			continue
		print(
			f"{schedule['origin']} to {schedule['destination']} "
			f"on {schedule['date']}: {status}"
		)
	return matches

