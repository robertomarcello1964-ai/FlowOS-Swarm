from dataclasses import dataclass, field
from typing import Callable, Optional

from .board import Board, Column, WorkItem
from .agents import (
    DeliveryAgent,
    DefineAgent,
    DiscoveryAgent,
    EmpathyAgent,
    LearningArchivist,
    RetroAgent,
    ReviewAgent,
    ScaleGuardianAgent,
    TeamAgent,
    LLM,
)


class HumanDecider:
    def approve_objective(self, draft: str, challenges: list[str]) -> str:
        return draft

    def confirm_gate(self, verdict: str, item: WorkItem) -> bool:
        return verdict == "proceed"

    def attend_review(self, agenda: list[str]) -> bool:
        return True


@dataclass
class CycleLog:
    entries: list[str] = field(default_factory=list)

    def add(self, entry: str) -> None:
        self.entries.append(entry)


class FlowOSSwarm:
    def __init__(self, human: Optional[HumanDecider] = None, llm: Optional[LLM] = None):
        self.board = Board()
        self.human = human or HumanDecider()
        self.log = CycleLog()
        self.empathy = EmpathyAgent(llm)
        self.define = DefineAgent(llm)
        self.discovery = DiscoveryAgent(llm)
        self.delivery = DeliveryAgent(llm)
        self.review = ReviewAgent(llm)
        self.retro = RetroAgent(llm)
        self.guardian = ScaleGuardianAgent(llm)
        self.archivist = LearningArchivist(llm)
        self.teams: list[TeamAgent] = []
        self.cycle = 0

    def add_team(self, team: TeamAgent) -> None:
        self.teams.append(team)

    def phase_empathise(self, stated_problem: str, stakeholder_notes: list[str]):
        result = self.empathy.run_session(stated_problem, stakeholder_notes)
        self.log.add(
            f"Empathy Session: stated={result.stated_problem!r} real={result.real_problems}"
        )
        return result

    def phase_define(self, draft_objective: str) -> WorkItem:
        assessment = self.define.stress_test(draft_objective)
        self.log.add(f"Objective stress-test: verdict={assessment.verdict}")
        final = self.human.approve_objective(draft_objective, assessment.challenges)
        mo = self.board.add(
            WorkItem(
                title=final,
                kind="management_objective",
                column=Column.MANAGEMENT_OBJECTIVE,
                owner="Leadership (human)",
            )
        )
        self.log.add(f"Management Objective set (human-approved): #{mo.id} {mo.title}")
        return mo

    def objective_alignment_session(self, mo_id: int) -> list[WorkItem]:
        team_objectives = []
        for team in self.teams:
            to = team.extract_objective(self.board, mo_id)
            team_objectives.append(to)
            self.log.add(f"Objective Alignment: {team.team_name} -> #{to.id} {to.title}")
        return team_objectives

    def start_cycle(self) -> None:
        self.cycle += 1
        self.log.add(f"--- Cycle {self.cycle} begins (four-week pulse) ---")

    def weekly_sync(self) -> list[str]:
        report = []
        for col, items in (
            (Column.DISCOVERY, self.board.in_column(Column.DISCOVERY)),
            (Column.DOING, self.board.in_column(Column.DOING)),
        ):
            for item in items:
                report.append(f"#{item.id} {item.title} in {col.value}")
        self.log.add(f"Weekly Sync cycle {self.cycle}: {report or 'board quiet'}")
        return report

    def run_discovery_gate(self, item_id: int) -> str:
        verdict = self.discovery.run_gate(self.board, item_id)
        if self.human.confirm_gate(verdict, self.board.items[item_id]):
            self.board.move(item_id, Column.DOING)
            self.log.add(f"Discovery Gate passed (human confirmed): #{item_id} -> Doing")
        else:
            self.discovery.park(
                self.board, item_id, f"Parked after gate: {self.board.items[item_id].title}"
            )
            verdict = "park"
            self.log.add(f"Discovery Gate parked item: #{item_id} -> Learning")
        return verdict

    def run_delivery(self, item_id: int) -> None:
        self.delivery.execute(self.board, item_id)
        self.log.add(f"Delivered to Review: #{item_id}")

    def value_review(self, item_id: int) -> None:
        agenda = self.review.prepare_agenda(self.board, item_id)
        if self.human.attend_review(agenda):
            self.review.confirm(self.board, item_id)
            self.log.add(f"Value Review held as conversation: #{item_id} -> Done")
        completed = self.board.propagate_completion()
        for to in completed:
            self.log.add(f"Team Objective complete: #{to.id} {to.title} -> Done")

    def retrospective(self, notes: list[str]) -> str:
        action = self.retro.analyse_and_act(self.board, notes)
        self.log.add(f"Retrospective single action: {action.action} (owner: {action.owner})")
        return action.action

    def end_cycle(self, retro_notes: list[str]) -> str:
        action = self.retrospective(retro_notes)
        report = self.guardian.audit(self.board)
        self.log.add(
            f"Guardian audit: wip={report.wip_warnings} breaks={report.chain_breaks} "
            f"gate_skips={report.gate_skips}"
        )
        self.log.add(f"--- Cycle {self.cycle} ends ---")
        return action

    def render_board(self) -> str:
        return self.board.render()
