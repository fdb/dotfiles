# Several agents, several passes, several sessions

Reverse engineering is long, wide, and easy to get confidently wrong. More than one reader, and notes that survive a change of session, address all three.

## Core discipline

Put this in the prompt of any agent given work in this area.

```
- You have one assigned area. Stay inside it; report anything outside it as a lead, do not pursue it.
- Write only in your own scratch directory. Do not change shared notes, the target, or another agent's files.
- Return the structured result you were asked for, with a place for every claim. Prose alone cannot be merged or checked.
- If you are verifying: you did not write this claim. Try to refute it from the target. Check every cited place.
- If you find nothing, say so and list what you examined.
```

## Independent passes

The same target analysed twice, independently, is the strongest check available without ground truth. Where two passes agree from different routes, the result is confirmed. Where they differ, one has made a mistake, and finding it usually corrects something that a single pass would have carried to the end: a wrong load address, a set-up routine taken for the processing routine, controls declared unused that are read elsewhere, a processor architecture that "is not in the image".

- Give every pass the same brief: the inputs, the goal, the definition of done, the evidence tags to use. Passes with a shared brief can be compared; passes with different goals cannot.
- A pass does not read another pass's findings until it has written its own.
- After the passes, adjudicate: list agreements, list disagreements, settle each disagreement by an experiment, and record which pass was right and why. The reasons are lessons about method.
- Different models, or one model with different starting points, both work. A pass that is weaker overall still catches errors of a stronger one.
- A clean-room rerun (no earlier code, data, labels or timings) is the form to use when the first pass may have built on a wrong early assumption.
- When passes differ in how far they got, look at what the furthest one did first. Usually it read the whole of the central routine before modelling anything, recognised a third-party component, and found an oracle for a subsystem.

## One coordinator, one writer

When several agents work on one project, one of them coordinates and is the only writer of the shared files: the findings, the hypothesis table, the coverage list, the names file. Every other agent gets a scratch directory of its own, writes only there, and returns a structured result that the coordinator merges. No agent changes the target, the shared notes, or another agent's directory. This prevents two readers from overwriting each other and keeps one account of what is known.

## Budget

Delegation spends agents, and exploring is more tempting than checking. Before the first wave, count: one unit of coverage is roughly one assignment, and each finding that survives needs one or two more for verification. Reserve the verification and the coverage critic first, then spend the rest on exploring, in order of priority. If the budget cannot verify every candidate, stop exploring, verify what you can, and report the project as incomplete with the unverified candidates listed as such. An unverified candidate is never relabelled as a finding.

## Coverage and its critic

The coverage list (see the main file) drives the assignments: each agent gets units from it, and each result updates it. After a wave, give the list, the overview and the current findings to a fresh agent as a coverage critic. It reads the target, runs nothing, and proposes coverage, not findings: entry points nobody mapped, parallel paths nobody compared, units closed without a place or a check behind them, exclusions without a reason, open questions from earlier passes that no unit addresses. The coordinator accepts or rejects each proposal and the next wave works the accepted ones. A deep project repeats this until the critic has nothing to add; a quick one records the critic's proposals as deferred.

## Splitting one pass across agents

A large target can be divided, with care that the pieces can be joined again.

- Split by area with a written boundary: for a review, by concern (secrets, network, debug features, components, storage, web content, sign-in, third-party libraries); for a listing, by address range or by slices of the decompiler output; for a document set, by chapter.
- One shared brief with hard rules: what is in scope, what must never be done (contact a discovered host, print a secret), the output schema, the evidence tags.
- Each agent returns places and evidence, not conclusions alone. A structured findings file (an entry per finding with status confirmed, needs validation, or rejected) joins better than prose.
- A coverage ledger records which areas were examined by whom, so that an unexamined area is visible as such.
- A second wave verifies: agents that did not make a finding try to refute it against the target. The instruction is plain: you did not write this; try to refute it; check every cited place, the entry point and the claimed effect; reconstruct the strongest control on the path; do not infer a stronger result than the evidence shows. The verifier returns a verdict and a corrected record, and the corrected record replaces the first wording. A finding that fails is marked rejected with the reason and stays in the file.
- Do not show hunters the findings already made as examples. They anchor the search on what is known. Give them the list of root causes to exclude, and nothing more.
- Each finding and hypothesis carries an identifier derived from its root cause, not from a line, an agent or a wave, so that the same thing found twice is merged and the same thing found in a later version is recognised.
- Wide, mechanical work (translating comments, cataloguing strings, checking a list of claims) parallelises well. Deciding what the central routine does is not helped by splitting.
- Include, with each slice of decompiler output, a short note on the quirks of that decompiler's output.

## Reviewers

A reader who did not do the work finds what the author cannot. The artefacts reference describes the council of reviewer kinds and the rubric. For analysis as for artefacts: give the reviewer the target and the tools, not the author's reasoning, and ask for spot checks with evidence.

## Across sessions

Context is lost at every compaction and every new session. What carries over is on disk.

- The project's instruction file holds the verify commands, the facts by evidence level, the scope and its basis, the tools table (including what is deliberately not installed), and the traps already paid for.
- A hand-off file at the end of a session: the goal, the observed state, the decisions with their reasons, the dead ends, the next step. The `handoff` skill writes it.
- For a long build, a self-contained plan per milestone, with its scope fence and its definition of done, that a fresh session can execute without the history.
- A "known, do not re-investigate" list saves time, and is dangerous: an entry belongs there only after a second, independent method confirmed it.
- A list of which files must be updated together when a fact changes (the specification, the names file, the generated listing, the page).
- Corrections are dated and added; the superseded text stays, marked as such.
- Results of an earlier pass are input, with rules: a confirmed result is carried over only if the relevant part of the target is unchanged, and it is re-verified once; anything open, blocked, deferred or out of scope before is current work now; a rejected claim suppresses only that exact claim; an earlier partial pass says nothing about what it did not record.
- The first task of a new session is to re-validate what the notes rely on: that the inputs have the recorded hashes, that the verify commands still pass, that addresses and offsets cited by the plan still point where they should.

## The person at the device

Some steps only a person can do, and the person's time is the scarce resource.

- Ask early for what only they have: the device, an account, a capture from their phone, a photograph of a board, the answer to "has this ever worked".
- Give a runbook, not a conversation: numbered steps, exact commands, what to watch for, what to paste back. Batch the steps that need the same set-up.
- When a step needs another network, elevated rights or hands, give the command and wait for the pasted output. Do not guess the result.
- Ask for physical observations precisely.
- Let the person judge what only a person can: which print is dark enough, which render sounds right. Prepare the comparison so that the judgement takes a minute.
- Tell them plainly what has and has not been tested on real hardware. "Nothing here has been tested against a device" belongs at the top when it is true.
- Their objections are information about the target that you do not have. Change course when they say you are on a narrow path.

## Before you report

- Shared files have one writer.
- Every delegated result was merged into the coverage list, with unexamined units visible.
- Each finding that matters was checked by an agent that did not make it.
- Disagreements between passes are settled by experiment and recorded.
- Budget for verification was kept and not spent on exploring.
