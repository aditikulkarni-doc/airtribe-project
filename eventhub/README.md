# EventHub

A backend API for a simplified event ticketing platform, built with Django and Django REST Framework. Users can browse events, reserve seats and cancel reservations.

## How to run

Requires Python 3.10 or newer. Run these from the `eventhub/` folder (the one containing `manage.py`).

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

The API is served at `http://127.0.0.1:8000/api/`. Run the tests with `python manage.py test events`.

## Endpoints

### Events

| Method | URL | What it does |
|---|---|---|
| GET | `/api/events/` | List events, ordered by date. Optional filters: `?status=upcoming` and `?venue=bangalore` (partial, case-insensitive) |
| POST | `/api/events/` | Create an event |
| GET | `/api/events/{id}/` | Get one event |
| PUT / PATCH | `/api/events/{id}/` | Update an event |
| DELETE | `/api/events/{id}/` | Delete an event and its reservations |

### Reservations

| Method | URL | What it does |
|---|---|---|
| GET | `/api/reservations/` | List reservations, newest first. Optional filter: `?event_id=1` (an invalid id returns `400`) |
| POST | `/api/reservations/` | Reserve seats (deducts them from the event) |
| GET | `/api/reservations/{id}/` | Get one reservation |
| PUT / PATCH | `/api/reservations/{id}/` | Edit attendee name or email. The event and seat count cannot be changed |
| DELETE | `/api/reservations/{id}/` | Delete a reservation; seats are returned if it was confirmed |
| POST | `/api/reservations/{id}/cancel/` | Cancel a reservation and return its seats |

## Sample requests

Create an event, `POST /api/events/`:

```json
{
  "title": "PyCon India 2027",
  "venue": "NIMHANS Convention Centre, Bangalore",
  "date": "2027-09-20",
  "total_seats": 500,
  "available_seats": 500,
  "status": "upcoming"
}
```

Reserve seats, `POST /api/reservations/`:

```json
{
  "event": 1,
  "attendee_name": "Priya Sharma",
  "attendee_email": "priya@example.com",
  "seats_reserved": 2
}
```

A reservation is rejected with `400` if it asks for fewer than 1 seat or more seats than are available, or if the event is completed or cancelled.

## Request logging

`events.middleware.RequestLoggingMiddleware` prints the method, path, status code and duration of every request to the terminal.

## A design decision

**Seat availability is stored on the event and updated automatically by reservation actions.** `available_seats` is deducted in `ReservationSerializer.create()`, in the same place the reservation is written, and returned on cancel or delete. To keep that number accurate, an existing reservation's event and seat count cannot be edited; the attendee cancels and reserves again. An organiser can still correct `available_seats` directly by updating the event, but it can never exceed `total_seats`.

**Known limitation:** the check and the deduction are not locked, so two simultaneous requests for the last seat could both succeed. A production system would wrap them in `transaction.atomic()` and lock the event row with `select_for_update()` on a database that supports row locks, such as PostgreSQL.

## Screenshots

These were taken in the browser using Django REST Framework's built-in API pages, with an event that has 3 seats.

**Successful reservation (201 Created)**

![Reservation created](screenshots/1_reservation_201_created.png)

**Overbooking failure (400 Bad Request)**

![Overbooking rejected](screenshots/2_overbooking_400_bad_request.png)

**Successful cancellation (200 OK)**

![Reservation cancelled](screenshots/3_cancellation_200_ok.png)

To repeat these requests in Postman, import `EventHub.postman_collection.json` and send the four requests in order while the server is running.
