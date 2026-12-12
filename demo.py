from flowos_swarm import FlowOSSwarm, TeamAgent


def main() -> None:
    swarm = FlowOSSwarm()
    swarm.add_team(TeamAgent("Platform Team", skills=["backend", "api", "ux"], capacity=4))

    empathy = swarm.phase_empathise(
        stated_problem="We need to be more agile",
        stakeholder_notes=[
            "Time-to-market is too slow; teams work hard but little ships",
            "We tried a transformation before and it did not work",
            "The thing nobody is saying: customer trust is eroding",
        ],
    )
    print("EMPATHY:", empathy.real_problems)

    mo = swarm.phase_define(
        "Become the most trusted partner for mid-market customers in our region"
    )
    print("\nBOARD after Define:\n" + swarm.render_board())

    team_objectives = swarm.objective_alignment_session(mo.id)
    to = team_objectives[0]

    swarm.start_cycle()
    tasks = swarm.discovery.decompose(swarm.board, to.id)
    for t in tasks:
        swarm.weekly_sync()
        verdict = swarm.run_discovery_gate(t.id)
        if verdict == "proceed":
            swarm.run_delivery(t.id)
            swarm.value_review(t.id)
    swarm.weekly_sync()
    action = swarm.end_cycle(
        ["Review attendance was thin again", "Discovery took longer than expected but paid off"]
    )
    print("\nBOARD after cycle 1:\n" + swarm.render_board())
    print("\nRETRO ACTION:", action)
    print("\nLOG:")
    for entry in swarm.log.entries:
        print(" -", entry)


if __name__ == "__main__":
    main()
