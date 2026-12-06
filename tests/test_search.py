import sqlite3
from datetime import date, timedelta
import unittest

from db import search_flights
from validation import validate_search


class ValidateSearchTests(unittest.TestCase):
    def test_accepts_flight_number_without_other_fields(self):
        self.assertEqual(validate_search({"flight_number": "ua123"}), [])

    def test_rejects_malformed_flight_number(self):
        errors = validate_search({"flight_number": "U123"})
        self.assertTrue(any("Flight number" in error for error in errors))

    def test_accepts_valid_future_route_search(self):
        criteria = {
            "origin": "dfw",
            "destination": "ord",
            "date": (date.today() + timedelta(days=1)).isoformat(),
        }
        self.assertEqual(validate_search(criteria), [])

    def test_accepts_origin_or_destination_without_other_fields(self):
        self.assertEqual(validate_search({"origin": "DFW"}), [])
        self.assertEqual(validate_search({"destination": "ORD"}), [])

    def test_requires_at_least_one_search_criterion(self):
        errors = validate_search({})
        self.assertTrue(any("Enter a flight number" in error for error in errors))
        date_only = validate_search({"date": "2026-12-14"})
        self.assertTrue(any("Enter a flight number" in error for error in date_only))

    def test_rejects_invalid_or_past_date(self):
        invalid_date = validate_search(
            {"origin": "DFW", "destination": "ORD", "date": "2026-02-30"}
        )
        self.assertTrue(any("YYYY-MM-DD" in error for error in invalid_date))

        past_date = (date.today() - timedelta(days=1)).isoformat()
        errors = validate_search(
            {"origin": "DFW", "destination": "ORD", "date": past_date}
        )
        self.assertTrue(any("past" in error for error in errors))

    def test_rejects_invalid_airport_codes_and_same_route(self):
        errors = validate_search(
            {
                "origin": "DF",
                "destination": "DF",
                "date": (date.today() + timedelta(days=1)).isoformat(),
            }
        )
        self.assertTrue(any("3-letter code" in error for error in errors))
        self.assertFalse(any("must be different" in error for error in errors))

        same_airport = validate_search(
            {
                "origin": "DFW",
                "destination": "dfw",
                "date": (date.today() + timedelta(days=1)).isoformat(),
            }
        )
        self.assertTrue(any("must be different" in error for error in same_airport))


class SearchFlightsTests(unittest.TestCase):
    def setUp(self):
        self.connection = sqlite3.connect(":memory:")
        self.connection.row_factory = sqlite3.Row
        self.connection.execute(
            """CREATE TABLE flights (
                id INTEGER PRIMARY KEY,
                flight_number TEXT NOT NULL,
                origin TEXT NOT NULL,
                destination TEXT NOT NULL,
                departure_date TEXT NOT NULL,
                departure_time TEXT NOT NULL
            )"""
        )
        self.connection.executemany(
            """INSERT INTO flights
               (id, flight_number, origin, destination, departure_date, departure_time)
               VALUES (?, ?, ?, ?, ?, ?)""",
            [
                (1, "UA123", "DFW", "ORD", "2026-12-14", "08:15"),
                (2, "UA123", "ORD", "DFW", "2026-12-15", "09:00"),
                (3, "AA456", "DFW", "ORD", "2026-12-14", "10:00"),
                (4, "UA789", "DFW", "LAX", "2026-12-14", "11:00"),
            ],
        )

    def tearDown(self):
        self.connection.close()

    def test_filters_by_flight_number(self):
        results = search_flights(
            {"flight_number": "ua123"}, self.connection
        )
        self.assertEqual([row["id"] for row in results], [1, 2])

    def test_filters_by_date_and_both_airports(self):
        results = search_flights(
            {
                "origin": "dfw",
                "destination": "ord",
                "date": "2026-12-14",
            },
            self.connection,
        )
        self.assertEqual([row["id"] for row in results], [1, 3])

    def test_filters_by_origin_or_destination_without_a_date(self):
        origin_results = search_flights({"origin": "dfw"}, self.connection)
        destination_results = search_flights(
            {"destination": "dfw"}, self.connection
        )
        self.assertEqual([row["id"] for row in origin_results], [1, 3, 4])
        self.assertEqual([row["id"] for row in destination_results], [2])

    def test_combines_all_provided_search_criteria(self):
        results = search_flights(
            {"flight_number": "ua123", "origin": "dfw"}, self.connection
        )
        self.assertEqual([row["id"] for row in results], [1])

    def test_does_not_run_an_unfiltered_search(self):
        with self.assertRaises(ValueError):
            search_flights({}, self.connection)


if __name__ == "__main__":
    unittest.main()
