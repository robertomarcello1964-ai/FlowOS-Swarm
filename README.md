# FlowOS Agentic Swarm

A runnable realization of the FlowOS framework (Rob van Linda, *FlowOS*) as an
agentic swarm. Each FlowOS role on the board is an agent; the board, gates, WIP
limits, and cadence are enforced in code.

## Mapping: FlowOS → swarm

| FlowOS element | Swarm component |
|---|---|
| Phase 1 Empathise / Empathy Session | `EmpathyAgent` — surfaces stated vs. real problems |
| Phase 2 Define / Management Objective | `DefineAgent` stress-tests; **human approves** (`HumanDecider`) |
| Column 02 Team Objective (autonomous extraction) | `TeamAgent` per team, chosen from skills + capacity |
| Column 03 Discovery Gate (validate before execution) | `DiscoveryAgent` — assumption mapping, proceed/pivot/park |
| Column 04 Doing, WIP 4 | `DeliveryAgent` + `Board` WIP enforcement |
| Column 05 Value Review (conversation, not TV) | `ReviewAgent` agenda + human attendance |
| Retrospective = exactly one action | `RetroAgent` |
| Learning Column | `LearningArchivist` |
| Phase 5 Scale / cultural drift detection | `ScaleGuardianAgent` audit |
| Weekly Sync, 4-week cycle, Quarterly Sync | `FlowOSSwarm.start_cycle / weekly_sync / end_cycle` |
| WIP 3 Management Objectives | `Board` WIP enforcement |

## Governance boundary (from the book)

The human decides. Agents propose, validate, and analyse; `HumanDecider` approves
objectives, confirms gate passage, and attends reviews. No agent may write a
Management Objective, choose a Team Objective for a team, or mark work Done
without review. This mirrors "the human was before the loop."

## Run

```bash
python3 demo.py                 # end-to-end simulated four-week cycle
python3 demo_library.py         # grounded Q&A over the FlowOS book (local Library/RAG)
python3 -m unittest discover -s tests -v
```

## Local Library (the "Libraries" concept, offline)

`flowos_swarm/library.py` is a minimal local knowledge base: documents are
chunked, indexed, and searched by term overlap, and `grounded_answer` composes
answers with source citations — the same idea as the Mistral Studio
*Libraries* page (RAG for agents), but fully local, no connector required.
`demo_library.py` indexes the FlowOS book transcript and answers framework
questions grounded in it.

Pure standard library, Python 3.10+. To bind agents to a real LLM, pass any
`llm(system, prompt) -> str` callable into `FlowOSSwarm(llm=...)`; without one,
agents run deterministic built-in heuristics so the swarm is fully runnable
and testable offline.
