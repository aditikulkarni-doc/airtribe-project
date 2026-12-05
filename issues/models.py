from abc import ABC, abstractmethod

VALID_STATUSES = ('open', 'in_progress', 'resolved', 'closed')
VALID_PRIORITIES = ('low', 'medium', 'high', 'critical')


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


class BaseEntity(ABC):
    @abstractmethod
    def validate(self):
        pass

    def to_dict(self):
        return {key: value for key, value in self.__dict__.items()}


class Reporter(BaseEntity):
    def __init__(self, id, name, email, team):
        self.id = id
        self.name = name
        self.email = email
        self.team = team

    def validate(self):
        if not _is_int(self.id):
            raise ValueError('ID must be an integer')
        if not self.name:
            raise ValueError('Name cannot be empty')
        if not isinstance(self.email, str) or '@' not in self.email:
            raise ValueError('Invalid email')


class Issue(BaseEntity):
    def __init__(self, id, title, description, status, priority, reporter_id):
        self.id = id
        self.title = title
        self.description = description
        self.status = status
        self.priority = priority
        self.reporter_id = reporter_id

    def validate(self):
        if not _is_int(self.id):
            raise ValueError('ID must be an integer')
        if not self.title:
            raise ValueError('Title cannot be empty')
        if self.status not in VALID_STATUSES:
            raise ValueError(
                f"Invalid status. Must be one of: {', '.join(VALID_STATUSES)}")
        if self.priority not in VALID_PRIORITIES:
            raise ValueError(
                f"Invalid priority. Must be one of: {', '.join(VALID_PRIORITIES)}")
        if not _is_int(self.reporter_id):
            raise ValueError('reporter_id must be an integer')

    def describe(self):
        return f"{self.title} [{self.priority}]"


class CriticalIssue(Issue):
    def describe(self):
        return f"[URGENT] {self.title} — needs immediate attention"


class LowPriorityIssue(Issue):
    def describe(self):
        return f"{self.title} — low priority, handle when free"
