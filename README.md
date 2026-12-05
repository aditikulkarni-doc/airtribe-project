# DevTrack

A minimal Django backend API for tracking engineering issues (a stripped-down GitHub Issues). Data is stored in two JSON files (`reporters.json`, `issues.json`) in the project root.

## Run the project

```bash
pip install -r requirements.txt
python manage.py runserver
```

The API is then available at `http://127.0.0.1:8000/api/`. No migrations are needed because no database is used (Django's "unapplied migrations" warning can be ignored).

On Windows, if you get "You don't have permission to access that port", pick another port: `python manage.py runserver 8080`.

## Project layout

```
manage.py
devtrack/        settings.py, urls.py   (includes issues.urls under /api/)
issues/
    models.py    BaseEntity, Reporter, Issue, CriticalIssue, LowPriorityIssue
    views.py     request handling + JSON file storage
    urls.py
issues.json / reporters.json
```

## Endpoints

| Method | URL | What it does |
|--------|-----|--------------|
| POST | `/api/reporters/` | Create a reporter (`id`, `name`, `email`, `team`) |
| GET | `/api/reporters/` | List all reporters |
| GET | `/api/reporters/?id=1` | Get one reporter (404 if not found) |
| POST | `/api/issues/` | Create an issue (`id`, `title`, `description`, `status`, `priority`, `reporter_id`). Response includes a `message` from `describe()` |
| GET | `/api/issues/` | List all issues |
| GET | `/api/issues/?id=1` | Get one issue (404 if not found) |
| GET | `/api/issues/?status=open` | List issues with the given status |

Allowed `status`: `open`, `in_progress`, `resolved`, `closed`. Allowed `priority`: `low`, `medium`, `high`, `critical`.

Errors return `{"error": "..."}` with 400 (validation failure, duplicate ID, unknown reporter, bad JSON) or 404 (not found).

### Example

`POST /api/issues/`

```json
{"id": 1, "title": "Login button not working on mobile",
 "description": "Users on iOS 17 cannot tap the login button",
 "status": "open", "priority": "critical", "reporter_id": 1}
```

201 response: the issue fields plus
`"message": "[URGENT] Login button not working on mobile — needs immediate attention"`.

Validation failure: `400 {"error": "Title cannot be empty"}`. Missing record: `404 {"error": "Issue not found"}`.

## Postman screenshots

### Success: `POST /api/reporters/` returns 201 Created

![POST reporter 201](screenshots/post-reporter-201.png)

### Success: `POST /api/issues/` (critical priority) returns 201 Created

![POST issue 201](screenshots/post-issue-201.png)

### Success: `GET /api/issues/` returns 200 OK

![GET issues 200](screenshots/get-issues-200.png)

### Failure: `POST /api/issues/` with an empty title returns 400 Bad Request

![POST issue 400](screenshots/post-issue-400.png)

### Failure: `GET /api/issues/?id=99` returns 404 Not Found

![GET issue 404](screenshots/get-issue-404.png)

## Design decision

**Validation lives in the model classes, and views only translate errors into HTTP responses.** `validate()` raises `ValueError`, and each view catches it and returns a 400 with the message. This keeps `views.py` free of business rules. The rules sit next to the data they protect, and any future caller (a script, a test) gets the same checks. It also makes the priority subclasses work naturally: the view picks the class, then calls the same `validate()` / `to_dict()` / `describe()` interface on whichever one it got (polymorphism).

Other choices: the view also rejects an issue whose `reporter_id` doesn't match an existing reporter, and rejects duplicate IDs, so the 1:many relationship stays consistent. `csrf_exempt` is applied to the API views because they are meant for Postman and API clients, not browser forms.
