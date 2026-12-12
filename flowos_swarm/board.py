from dataclasses import dataclass, field
from enum import Enum
from itertools import count


class Column(str, Enum):
    MANAGEMENT_OBJECTIVE = "01 Management Objective"
    TEAM_OBJECTIVE = "02 Team Objective"
    DISCOVERY = "03 Key Results & Discovery"
    DOING = "04 Doing"
    REVIEW = "05 Review"
    DONE = "06 Done"
    LEARNING = "Learning"


FLOW_ORDER = [
    Column.MANAGEMENT_OBJECTIVE,
    Column.TEAM_OBJECTIVE,
    Column.DISCOVERY,
    Column.DOING,
    Column.REVIEW,
    Column.DONE,
]

WIP_LIMITS = {
    Column.MANAGEMENT_OBJECTIVE: 3,
    Column.DISCOVERY: 3,
    Column.DOING: 4,
}

ALLOWED_MOVES = {
    Column.MANAGEMENT_OBJECTIVE: {Column.TEAM_OBJECTIVE},
    Column.TEAM_OBJECTIVE: {Column.DISCOVERY, Column.DONE},
    Column.DISCOVERY: {Column.DOING, Column.LEARNING},
    Column.DOING: {Column.REVIEW},
    Column.REVIEW: {Column.DONE},
    Column.LEARNING: set(),
    Column.DONE: set(),
}


class GateViolation(Exception):
    pass


class WipLimitExceeded(Exception):
    pass


@dataclass
class WorkItem:
    title: str
    kind: str
    column: Column = Column.MANAGEMENT_OBJECTIVE
    parent_id: int | None = None
    owner: str = ""
    validated: bool = False
    reviewed: bool = False
    id: int = field(default_factory=count(1).__next__)

    def why_chain(self, board: "Board") -> list[str]:
        chain = [self.title]
        current = self
        while current.parent_id is not None:
            parent = board.items[current.parent_id]
            chain.append(parent.title)
            current = parent
        return list(reversed(chain))


class Board:
    def __init__(self):
        self.items: dict[int, WorkItem] = {}

    def add(self, item: WorkItem) -> WorkItem:
        self._check_wip(item.column)
        self.items[item.id] = item
        return item

    def in_column(self, column: Column) -> list[WorkItem]:
        return [i for i in self.items.values() if i.column == column]

    def _check_wip(self, column: Column) -> None:
        limit = WIP_LIMITS.get(column)
        if limit is not None and len(self.in_column(column)) >= limit:
            raise WipLimitExceeded(f"WIP limit {limit} reached for {column.value}")

    def move(self, item_id: int, target: Column) -> WorkItem:
        item = self.items[item_id]
        if target not in ALLOWED_MOVES[item.column]:
            raise GateViolation(
                f"Illegal move {item.column.value} -> {target.value} for item {item_id}"
            )
        if target == Column.DOING:
            if item.column != Column.DISCOVERY or not item.validated:
                raise GateViolation(
                    "Discovery Gate: no task enters Doing without validation"
                )
        if (
            target == Column.DONE
            and item.column != Column.REVIEW
            and item.kind in ("task", "discovery_task")
        ):
            raise GateViolation("Only reviewed work moves to Done")
        if target == Column.DONE and item.kind == "task" and not item.reviewed:
            raise GateViolation("Review column must confirm value before Done")
        self._check_wip(target)
        item.column = target
        return item

    def validate(self, item_id: int) -> WorkItem:
        item = self.items[item_id]
        if item.column != Column.DISCOVERY:
            raise GateViolation("Only items in Discovery can be validated")
        item.validated = True
        return item

    def confirm_review(self, item_id: int) -> WorkItem:
        item = self.items[item_id]
        if item.column != Column.REVIEW:
            raise GateViolation("Only items in Review can be confirmed")
        item.reviewed = True
        return item

    def propagate_completion(self) -> list[WorkItem]:
        completed = []
        for team_obj in self.in_column(Column.TEAM_OBJECTIVE):
            children = [
                i for i in self.items.values() if i.parent_id == team_obj.id
            ]
            if children and all(c.column == Column.DONE for c in children):
                self.move(team_obj.id, Column.DONE)
                completed.append(team_obj)
        return completed

    def render(self) -> str:
        lines = []
        for col in FLOW_ORDER + [Column.LEARNING]:
            items = self.in_column(col)
            limit = WIP_LIMITS.get(col)
            header = f"{col.value} ({len(items)}" + (f"/{limit}" if limit else "") + ")"
            lines.append(header)
            for i in items:
                flags = []
                if i.validated:
                    flags.append("validated")
                if i.reviewed:
                    flags.append("reviewed")
                suffix = f" [{' '.join(flags)}]" if flags else ""
                lines.append(f"  - #{i.id} {i.title}{suffix}")
        return "\n".join(lines)
