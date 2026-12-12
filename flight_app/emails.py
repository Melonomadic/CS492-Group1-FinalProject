def generate_cancellation_email(
	passenger_name,
	flight_number,
	departure_airport,
	arrival_airport,
	departure_time,
	airline_name,
	airline_phone,
	rebooking_link
):
	subject = "Important: Your Flight Has Been Cancelled"

	body = f"""
Hello {passenger_name},

We regret to inform you that your scheduled flight has been cancelled.

Flight Details:
Flight Number: {flight_number}
Departure: {departure_airport}
Arrival: {arrival_airport}
Scheduled Departure: {departure_time}

We sincerely apologize for the inconvenience.

To reserve a new flight, please visit:
{rebooking_link}

For assistance, contact {airline_name}
Customer Service: {airline_phone}

Thank you for your understanding.

Sincerely,
{airline_name} Customer Support Team
"""

	return subject, body
