"""Review state is independent of which widgets happen to be visible."""
from dataclasses import dataclass
from pathlib import Path
from .files import check, Skip

PAGE_SIZE = 50


@dataclass
class Row:
    path: Path
    token: str | None
    stem: str
    status: str
    selected: bool = False

    @property
    def eligible(self):
        return self.token is not None and self.status not in ('Renamed', 'Restored')

    def matches(self, query, kind, state):
        if kind != 'All types' and self.path.suffix.lower() != '.' + kind.lower():
            return False
        if state == 'Selected' and not self.selected:
            return False
        if state == 'Issues':
            if self.status in ('Ready', 'Renamed', 'Restored'):
                return False
        elif state not in ('Selected','All statuses') and state != self.status:
            return False
        return query.casefold().strip() in f'{self.path.name} {self.stem} {self.status}'.casefold()


def validate(rows):
    """Reject ambiguous edits across pages before asking for confirmation."""
    destinations = {}
    bad = False
    for row in rows:
        try:
            check(row.stem)
            name = (row.stem + row.path.suffix).casefold()
            if name in destinations:
                destinations[name].status = 'Duplicate name'
                raise Skip('Duplicate name')
            destinations[name] = row
            row.status = 'Ready'
        except Skip as exc:
            row.status = str(exc)
            bad = True
    return not bad
