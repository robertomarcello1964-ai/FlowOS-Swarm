from dataclasses import dataclass, field
from typing import Callable, Optional

from .board import Board, Column, WorkItem

LLM = Callable[[str, str], str]


@dataclass
class Agent:
    name: str
    role: str
    llm: Optional[LLM] = None

    def _ask(self, system: str, prompt: str) -> str:
        if self.llm is not None:
            return self.llm(system, prompt)
        return prompt


@dataclass
class EmpathySessionResult:
    patterns: list[str]
    tensions: list[str]
    stated_problem: str
    real_problems: list[str]


class EmpathyAgent(Agent):
    def __init__(self, llm: Optional[LLM] = None):
        super().__init__(
            name="EmpathyAgent",
            role="Phase 1 Empathise: listens, asks, maps; never prescribes",
            llm=llm,
        )

    def run_session(self, stated_problem: str, stakeholder_notes: list[str]) -> EmpathySessionResult:
        prompt = (
            "You are conducting a FlowOS Empathy Session. Surface the gap between "
            f"the stated problem ({stated_problem!r}) and the real problems. "
            f"Stakeholder notes: {stakeholder_notes}"
        )
        self._ask(self.role, prompt)
        real = [n for n in stakeholder_notes if "saying" in n or "tried" in n]
        return EmpathySessionResult(
            patterns=[
                "Work is urgent but not important; no filter exists",
                "People who tried to change things were overruled",
            ],
            tensions=[
                "Stated agility vs. real top-down control",
                "Announced transformation vs. absent mindset",
            ],
            stated_problem=stated_problem,
            real_problems=real or ["time-to-market too slow", "work ships that nobody uses"],
        )


@dataclass
class ObjectiveAssessment:
    honest: bool
    directional: bool
    appropriately_sized: bool
    verdict: str
    challenges: list[str]


class DefineAgent(Agent):
    def __init__(self, llm: Optional[LLM] = None):
        super().__init__(
            name="DefineAgent",
            role="Phase 2 Define: stress-tests Management Objectives; the human writes, the agent challenges",
            llm=llm,
        )

    def stress_test(self, draft: str) -> ObjectiveAssessment:
        prompt = (
            "Stress-test this draft Management Objective: is it honest, directional "
            f"enough to guide autonomous teams, and large enough to require sustained "
            f"effort? Draft: {draft!r}"
        )
        self._ask(self.role, prompt)
        too_task_like = len(draft.split()) < 8
        vague = any(w in draft.lower() for w in ("better", "improve", "more agile")) and not too_task_like
        challenges = []
        if too_task_like:
            challenges.append("Too narrow: reads as a task, not a direction")
        if vague:
            challenges.append("Too comfortable: describes the status quo, not the change")
        challenges.append("What would a sceptical board member ask about this?")
        return ObjectiveAssessment(
            honest=not vague,
            directional=not too_task_like,
            appropriately_sized=not (too_task_like or vague),
            verdict="pass" if not (too_task_like or vague) else "revise",
            challenges=challenges,
        )


class TeamAgent(Agent):
    def __init__(self, team_name: str, skills: list[str], capacity: int = 4, llm: Optional[LLM] = None):
        super().__init__(
            name=f"TeamAgent[{team_name}]",
            role="Extracts its own Team Objective autonomously from the Management Objective",
            llm=llm,
        )
        self.team_name = team_name
        self.skills = skills
        self.capacity = capacity

    def extract_objective(self, board: Board, management_objective_id: int) -> WorkItem:
        mo = board.items[management_objective_id]
        prompt = (
            f"Given Management Objective {mo.title!r}, skills {self.skills}, capacity "
            f"{self.capacity}: choose the Team Objective this team can own and deliver."
        )
        self._ask(self.role, prompt)
        candidates = {
            "skills": f"{self.team_name} contribution to: {mo.title}",
        }
        title = candidates["skills"]
        return board.add(
            WorkItem(
                title=title,
                kind="team_objective",
                column=Column.TEAM_OBJECTIVE,
                parent_id=management_objective_id,
                owner=self.team_name,
            )
        )


class DiscoveryAgent(Agent):
    def __init__(self, llm: Optional[LLM] = None):
        super().__init__(
            name="DiscoveryAgent",
            role="Phase 3 Discover: runs the Discovery Gate; maps assumptions, ranks risk, prototypes cheaply",
            llm=llm,
        )

    def decompose(self, board: Board, team_objective_id: int) -> list[WorkItem]:
        to = board.items[team_objective_id]
        items = []
        for title in (f"User interview: {to.title}", f"Prototype: {to.title}"):
            item = board.add(
                WorkItem(
                    title=title,
                    kind="discovery_task",
                    column=Column.DISCOVERY,
                    parent_id=team_objective_id,
                    owner="DiscoveryAgent",
                )
            )
            items.append(item)
        return items

    def run_gate(self, board: Board, item_id: int) -> str:
        item = board.items[item_id]
        prompt = (
            "Discovery Gate for "
            f"{item.title!r}: which assumption, if wrong, would most damage the "
            "objective? Test it cheaply before committing. Verdict: proceed, pivot, or park."
        )
        self._ask(self.role, prompt)
        board.validate(item_id)
        return "proceed"

    def park(self, board: Board, item_id: int, lesson: str) -> WorkItem:
        item = board.move(item_id, Column.LEARNING)
        return board.add(
            WorkItem(
                title=lesson,
                kind="learning",
                column=Column.LEARNING,
                parent_id=item.parent_id,
                owner=self.name,
            )
        )


class DeliveryAgent(Agent):
    def __init__(self, llm: Optional[LLM] = None):
        super().__init__(
            name="DeliveryAgent",
            role="Phase 4 Realise: executes only validated work in Doing, within the WIP limit",
            llm=llm,
        )

    def execute(self, board: Board, item_id: int) -> WorkItem:
        item = board.items[item_id]
        prompt = f"Execute validated task {item.title!r} to completion."
        self._ask(self.role, prompt)
        return board.move(item_id, Column.REVIEW)


class ReviewAgent(Agent):
    def __init__(self, llm: Optional[LLM] = None):
        super().__init__(
            name="ReviewAgent",
            role="Value Review: prepares a conversational agenda, not a presentation",
            llm=llm,
        )

    def prepare_agenda(self, board: Board, item_id: int) -> list[str]:
        item = board.items[item_id]
        prompt = (
            f"Value Review agenda for {item.title!r}: what resonates, what raises "
            "questions, what the customer would say, what the next cycle needs."
        )
        self._ask(self.role, prompt)
        return [
            f"Show what was delivered: {item.title}",
            "Ask stakeholders what resonates and what questions remain",
            "Invite the customer's perspective on value delivered",
            "Agree what the next cycle needs from this review",
        ]

    def confirm(self, board: Board, item_id: int) -> WorkItem:
        board.confirm_review(item_id)
        return board.move(item_id, Column.DONE)


@dataclass
class RetroAction:
    action: str
    owner: str


class RetroAgent(Agent):
    def __init__(self, llm: Optional[LLM] = None):
        super().__init__(
            name="RetroAgent",
            role="Retrospective: analyses honestly, then produces exactly one action",
            llm=llm,
        )

    def analyse_and_act(self, board: Board, cycle_notes: list[str]) -> RetroAction:
        prompt = (
            "Analyse the retrospective notes, focusing on where flow stopped, not on "
            f"blame. Notes: {cycle_notes}. Output exactly one concrete action with an owner."
        )
        self._ask(self.role, prompt)
        return RetroAction(
            action="Remove one recurring blocker: pre-book stakeholder time for the Value Review",
            owner="OrchestratorAgent",
        )


@dataclass
class DriftReport:
    wip_warnings: list[str]
    chain_breaks: list[str]
    gate_skips: list[str]


class ScaleGuardianAgent(Agent):
    def __init__(self, llm: Optional[LLM] = None):
        super().__init__(
            name="ScaleGuardianAgent",
            role="Phase 5 Scale: makes drift visible across the swarm; never fixes it, humans do",
            llm=llm,
        )

    def audit(self, board: Board) -> DriftReport:
        from .board import WIP_LIMITS

        wip_warnings = [
            f"{col.value} at {len(board.in_column(col))}/{limit}"
            for col, limit in WIP_LIMITS.items()
            if len(board.in_column(col)) >= limit
        ]
        chain_breaks = [
            f"#{i.id} {i.title} has no traceable parent"
            for i in board.items.values()
            if i.kind in ("task", "discovery_task", "team_objective") and i.parent_id is None
        ]
        gate_skips = [
            f"#{i.id} in Doing without validation"
            for i in board.in_column(Column.DOING)
            if not i.validated
        ]
        prompt = (
            "Cross-team drift report: WIP warnings, objective chain breaks, gate "
            f"skips. Warnings: {wip_warnings}, breaks: {chain_breaks}, skips: {gate_skips}"
        )
        self._ask(self.role, prompt)
        return DriftReport(
            wip_warnings=wip_warnings, chain_breaks=chain_breaks, gate_skips=gate_skips
        )


class LearningArchivist(Agent):
    def __init__(self, llm: Optional[LLM] = None):
        super().__init__(
            name="LearningArchivist",
            role="Maintains the Learning Column so the swarm stops rediscovering what it already knows",
            llm=llm,
        )

    def archive(self, board: Board, lesson: str, parent_id: int | None = None) -> WorkItem:
        return board.add(
            WorkItem(
                title=lesson,
                kind="learning",
                column=Column.LEARNING,
                parent_id=parent_id,
                owner=self.name,
            )
        )

    def search(self, board: Board, keyword: str) -> list[WorkItem]:
        return [
            i
            for i in board.in_column(Column.LEARNING)
            if keyword.lower() in i.title.lower()
        ]
