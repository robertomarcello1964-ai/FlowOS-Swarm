import unittest

from flowos_swarm import (
    Board,
    Column,
    FlowOSSwarm,
    GateViolation,
    TeamAgent,
    WipLimitExceeded,
    WorkItem,
)


class BoardRulesTest(unittest.TestCase):
    def setUp(self):
        self.board = Board()
        self.mo = self.board.add(WorkItem("Strategic intent", "management_objective"))
        self.to = self.board.add(
            WorkItem("Team increment", "team_objective", Column.TEAM_OBJECTIVE, parent_id=self.mo.id)
        )

    def test_wip_limit_management_objectives(self):
        self.board.add(WorkItem("MO 2", "management_objective"))
        self.board.add(WorkItem("MO 3", "management_objective"))
        with self.assertRaises(WipLimitExceeded):
            self.board.add(WorkItem("MO overflow", "management_objective"))

    def test_wip_limit_doing(self):
        for n in range(4):
            task = self.board.add(
                WorkItem(f"Task {n}", "task", Column.DISCOVERY, parent_id=self.to.id)
            )
            self.board.validate(task.id)
            self.board.move(task.id, Column.DOING)
        fifth = self.board.add(
            WorkItem("Task 5", "task", Column.DISCOVERY, parent_id=self.to.id)
        )
        self.board.validate(fifth.id)
        with self.assertRaises(WipLimitExceeded):
            self.board.move(fifth.id, Column.DOING)

    def test_discovery_gate_blocks_unvalidated_work(self):
        task = self.board.add(
            WorkItem("Task", "task", Column.DISCOVERY, parent_id=self.to.id)
        )
        with self.assertRaises(GateViolation):
            self.board.move(task.id, Column.DOING)
        self.board.validate(task.id)
        self.board.move(task.id, Column.DOING)

    def test_done_requires_review(self):
        task = self.board.add(WorkItem("Task", "task", Column.DISCOVERY, parent_id=self.to.id))
        self.board.validate(task.id)
        self.board.move(task.id, Column.DOING)
        with self.assertRaises(GateViolation):
            self.board.move(task.id, Column.DONE)
        self.board.move(task.id, Column.REVIEW)
        with self.assertRaises(GateViolation):
            self.board.move(task.id, Column.DONE)
        self.board.confirm_review(task.id)
        self.board.move(task.id, Column.DONE)

    def test_traceability_chain(self):
        task = self.board.add(WorkItem("Task", "task", Column.DISCOVERY, parent_id=self.to.id))
        chain = task.why_chain(self.board)
        self.assertEqual(chain, ["Strategic intent", "Team increment", "Task"])

    def test_team_objective_completes_when_children_done(self):
        task = self.board.add(WorkItem("Task", "task", Column.DISCOVERY, parent_id=self.to.id))
        self.board.validate(task.id)
        self.board.move(task.id, Column.DOING)
        self.board.move(task.id, Column.REVIEW)
        self.board.confirm_review(task.id)
        self.board.move(task.id, Column.DONE)
        completed = self.board.propagate_completion()
        self.assertEqual([c.id for c in completed], [self.to.id])


class SwarmCycleTest(unittest.TestCase):
    def test_full_cycle(self):
        swarm = FlowOSSwarm()
        swarm.add_team(TeamAgent("Team", ["backend"], capacity=4))
        swarm.phase_empathise("be more agile", ["nobody is saying: trust is eroding"])
        mo = swarm.phase_define("Become the most trusted partner for our customers")
        tos = swarm.objective_alignment_session(mo.id)
        swarm.start_cycle()
        for task in swarm.discovery.decompose(swarm.board, tos[0].id):
            self.assertEqual(swarm.run_discovery_gate(task.id), "proceed")
            swarm.run_delivery(task.id)
            swarm.value_review(task.id)
        action = swarm.end_cycle(["review attendance thin"])
        self.assertTrue(action)
        done = swarm.board.in_column(Column.DONE)
        kinds = {i.kind for i in done}
        self.assertIn("discovery_task", kinds)
        self.assertIn("team_objective", kinds)
        audit = swarm.guardian.audit(swarm.board)
        self.assertEqual(audit.gate_skips, [])
        self.assertEqual(audit.chain_breaks, [])


if __name__ == "__main__":
    unittest.main()
