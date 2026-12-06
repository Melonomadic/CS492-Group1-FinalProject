from collections.abc import Iterable, Mapping
from typing import Any


def search_flight_status(
	flights: Iterable[Mapping[str, Any]],
	flight_number: str | None = None,
	origin: str | None = None,
	destination: str | None = None,
) -> list[Mapping[str, Any]]:
	"""Return flights matching a flight number, origin, and/or destination.

	Flight records should use the keys ``flight_number``, ``origin``,
	``destination``, and ``status``. When multiple criteria are provided,
	all must match. Text comparisons ignore surrounding whitespace and case.
	"""
	criteria = {
		"flight_number": flight_number,
		"origin": origin,
		"destination": destination,
	}
	criteria = {
		key: value.strip().casefold()
		for key, value in criteria.items()
		if value is not None and value.strip()
	}
	if not criteria:
		raise ValueError("Provide a flight number, origin, or destination.")

	return [
		flight
		for flight in flights
		if all(
			str(flight.get(key, "")).strip().casefold() == expected
			for key, expected in criteria.items()
		)
	]
