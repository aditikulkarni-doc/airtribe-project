import json

from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import CriticalIssue, Issue, LowPriorityIssue, Reporter

ISSUES_FILE = settings.BASE_DIR / 'issues.json'
REPORTERS_FILE = settings.BASE_DIR / 'reporters.json'


def load(path):
    if not path.exists():
        return []
    with open(path, 'r') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save(path, records):
    with open(path, 'w') as f:
        json.dump(records, f, indent=2)


def parse_body(request):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ValueError('Invalid JSON body')
    if not isinstance(data, dict):
        raise ValueError('Invalid JSON body')
    return data


def parse_int_param(request, name):
    """Return the int query param, None if absent; ValueError if not an int."""
    raw = request.GET.get(name)
    if raw is None:
        return None
    try:
        return int(raw)
    except ValueError:
        raise ValueError(f'{name} must be an integer')


def check_fields(data, fields):
    missing = [f for f in fields if f not in data]
    if missing:
        raise ValueError(f"Missing fields: {', '.join(missing)}")


# ---------- Reporters ----------

@csrf_exempt
@require_http_methods(['GET', 'POST'])
def reporters(request):
    if request.method == 'POST':
        return create_reporter(request)
    return get_reporters(request)


def create_reporter(request):
    try:
        data = parse_body(request)
        check_fields(data, ['id', 'name', 'email', 'team'])
        reporter = Reporter(data['id'], data['name'], data['email'], data['team'])
        reporter.validate()
    except ValueError as e:
        return JsonResponse({'error': str(e)}, status=400)

    records = load(REPORTERS_FILE)
    if any(r['id'] == reporter.id for r in records):
        return JsonResponse({'error': 'Reporter ID already exists'}, status=400)
    records.append(reporter.to_dict())
    save(REPORTERS_FILE, records)
    return JsonResponse(reporter.to_dict(), status=201)


def get_reporters(request):
    try:
        reporter_id = parse_int_param(request, 'id')
    except ValueError as e:
        return JsonResponse({'error': str(e)}, status=400)
    records = load(REPORTERS_FILE)
    if reporter_id is None:
        return JsonResponse(records, safe=False, status=200)
    for r in records:
        if r['id'] == reporter_id:
            return JsonResponse(r, status=200)
    return JsonResponse({'error': 'Reporter not found'}, status=404)


# ---------- Issues ----------

@csrf_exempt
@require_http_methods(['GET', 'POST'])
def issues(request):
    if request.method == 'POST':
        return create_issue(request)
    return get_issues(request)


def create_issue(request):
    try:
        data = parse_body(request)
        check_fields(data, ['id', 'title', 'description', 'status',
                            'priority', 'reporter_id'])
        args = (data['id'], data['title'], data['description'],
                data['status'], data['priority'], data['reporter_id'])
        if data['priority'] == 'critical':
            issue = CriticalIssue(*args)
        elif data['priority'] == 'low':
            issue = LowPriorityIssue(*args)
        else:
            issue = Issue(*args)
        issue.validate()
    except ValueError as e:
        return JsonResponse({'error': str(e)}, status=400)

    if not any(r['id'] == issue.reporter_id for r in load(REPORTERS_FILE)):
        return JsonResponse({'error': 'Reporter not found'}, status=400)
    records = load(ISSUES_FILE)
    if any(r['id'] == issue.id for r in records):
        return JsonResponse({'error': 'Issue ID already exists'}, status=400)

    records.append(issue.to_dict())
    save(ISSUES_FILE, records)

    response_data = issue.to_dict()
    response_data['message'] = issue.describe()
    return JsonResponse(response_data, status=201)


def get_issues(request):
    try:
        issue_id = parse_int_param(request, 'id')
    except ValueError as e:
        return JsonResponse({'error': str(e)}, status=400)
    status = request.GET.get('status')
    records = load(ISSUES_FILE)

    if issue_id is not None:
        for r in records:
            if r['id'] == issue_id:
                return JsonResponse(r, status=200)
        return JsonResponse({'error': 'Issue not found'}, status=404)
    if status is not None:
        records = [r for r in records if r['status'] == status]
    return JsonResponse(records, safe=False, status=200)
