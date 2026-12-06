"""Look up and display a flight's current status using Aviationstack."""

from datetime import date as Date
import json
import os
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen


API_URL = "https://api.aviationstack.com/v1/flights"
FLIGHT_PATTERN = re.compile(r"^[A-Z0-9]{2,3}\d{1,4}$", re.IGNORECASE)


def display_flight_status(search_terms: str) -> str:
	"""Search for a flight number, optionally followed by an ISO date.

	Requires an Aviationstack API key in ``AVIATIONSTACK_API_KEY``. Returns
	and prints a concise status; invalid terms and lookup failures are reported
	without presenting an unverified status as fact.
	"""
	parts = search_terms.strip().split()
	if not parts or len(parts) > 2 or not FLIGHT_PATTERN.fullmatch(parts[0]):
		message = "Enter a valid flight number (for example, AA100) and optional date (YYYY-MM-DD)."
		print(message)
		return message

	flight_number = parts[0].upper()
	params = {"flight_iata": flight_number}
	if len(parts) == 2:
		try:
			Date.fromisoformat(parts[1])
		except ValueError:
			message = "Invalid date. Use YYYY-MM-DD."
			print(message)
			return message
		params["flight_date"] = parts[1]

	api_key = os.environ.get("AVIATIONSTACK_API_KEY")
	if not api_key:
		message = "Flight status unavailable: set AVIATIONSTACK_API_KEY to enable live lookup."
		print(message)
		return message

	params["access_key"] = api_key
	request_url = f"{API_URL}?{urlencode(params)}"
	try:
		with urlopen(request_url, timeout=10) as response:
			payload = json.loads(response.read().decode("utf-8"))
	except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as error:
		message = f"Flight status lookup failed: {error}"
		print(message)
		return message

	if payload.get("error"):
		message = "Flight status lookup failed: the flight data provider returned an error."
		print(message)
		return message

	flights = payload.get("data") or []
	if not flights:
		message = f"No flight found for {flight_number}."
		print(message)
		return message

	flight = flights[0]
	provider_status = str(flight.get("flight_status", "")).lower()
	delays = (
		(flight.get("departure") or {}).get("delay"),
		(flight.get("arrival") or {}).get("delay"),
	)
	has_delay = any(isinstance(delay, (int, float)) and delay > 0 for delay in delays)
	if provider_status in {"cancelled", "canceled"}:
		status = "canceled"
	elif provider_status == "delayed" or has_delay:
		status = "delayed"
	elif provider_status in {"scheduled", "active", "landed"}:
		status = "on time"
	else:
		message = f"Status unavailable for {flight_number}: provider status is not conclusive."
		print(message)
		return message

	message = f"{flight_number}: {status}"
	print(message)
	return message


if __name__ == "__main__":
	display_flight_status(input("Enter flight number [and optional date YYYY-MM-DD]: "))
