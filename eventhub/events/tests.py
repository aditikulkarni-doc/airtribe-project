from rest_framework.test import APITestCase

from .models import Event, Reservation


class EventHubTests(APITestCase):

    def setUp(self):
        self.event = Event.objects.create(
            title='PyCon India', venue='NIMHANS, Bangalore', date='2027-09-20',
            total_seats=3, available_seats=3,
        )

    def reserve(self, seats=2, **extra):
        return self.client.post('/api/reservations/', {
            'event': self.event.id, 'attendee_name': 'Priya Sharma',
            'attendee_email': 'priya@example.com', 'seats_reserved': seats, **extra,
        }, format='json')

    def seats_left(self):
        self.event.refresh_from_db()
        return self.event.available_seats

    def test_create_and_filter_events(self):
        response = self.client.post('/api/events/', {
            'title': 'DjangoCon', 'venue': 'Pune', 'date': '2027-10-01',
            'total_seats': 10, 'available_seats': 10, 'status': 'completed',
        }, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(len(self.client.get('/api/events/').data), 2)
        self.assertEqual(len(self.client.get('/api/events/?status=upcoming').data), 1)
        self.assertEqual(len(self.client.get('/api/events/?venue=bangalore').data), 1)

    def test_available_cannot_exceed_total(self):
        url = f'/api/events/{self.event.id}/'
        response = self.client.patch(url, {'available_seats': 4}, format='json')
        self.assertEqual(response.status_code, 400)
        response = self.client.patch(url, {'available_seats': 1}, format='json')
        self.assertEqual(response.status_code, 200)

    def test_reservation_deducts_seats(self):
        response = self.reserve()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['status'], 'confirmed')
        self.assertEqual(self.seats_left(), 1)
        event = self.client.get(f'/api/events/{self.event.id}/').data
        self.assertEqual(event['reservations_count'], 1)

    def test_overbooking_and_zero_seats_rejected(self):
        self.reserve()
        response = self.reserve()
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data['non_field_errors'], ['Only 1 seat(s) available.'])
        self.assertEqual(self.reserve(seats=0).status_code, 400)
        self.assertEqual(self.seats_left(), 1)

    def test_cannot_reserve_closed_event(self):
        self.event.status = 'cancelled'
        self.event.save()
        self.assertEqual(self.reserve().status_code, 400)

    def test_cancel_restores_seats_once(self):
        url = f"/api/reservations/{self.reserve().data['id']}/cancel/"
        response = self.client.post(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['status'], 'cancelled')
        self.assertEqual(self.client.post(url).status_code, 400)
        self.assertEqual(self.seats_left(), 3)

    def test_edit_and_delete_keep_seat_count_correct(self):
        url = f"/api/reservations/{self.reserve().data['id']}/"
        response = self.client.patch(url, {'attendee_name': 'P. Sharma'}, format='json')
        self.assertEqual(response.status_code, 200)
        response = self.client.patch(url, {'seats_reserved': 3}, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.seats_left(), 3)

    def test_filter_reservations_by_event(self):
        self.reserve()
        self.assertEqual(len(self.client.get(f'/api/reservations/?event_id={self.event.id}').data), 1)
        self.assertEqual(len(self.client.get('/api/reservations/?event_id=999').data), 0)
        self.assertEqual(Reservation.objects.count(), 1)

    def test_invalid_event_id_filter_returns_400(self):
        for value in ('abc', '1.5', '99999999999999999999999'):
            response = self.client.get(f'/api/reservations/?event_id={value}')
            self.assertEqual(response.status_code, 400)
