# Artefacts that build understanding

Findings in a text file answer the question of the one who asked. An artefact lets someone else, or the same person in three months, see how the thing works. Make one when the user wants to understand, teach or present the target, and propose one when the findings are hard to hold in the head: many parts, a layout in space or time, a process with steps.

Each artefact is made by a script from data the analysis already has, so that it can be made again when the data changes. A diagram drawn by hand from memory goes stale and can be wrong without anyone noticing.

## Core discipline

Put this in the prompt of any agent given work in this area.

```
- Generate from data by script. No figure is drawn from memory.
- Every claim shown links to its evidence or carries its level.
- Label reconstructions as reconstructions, and reading aids as fallible.
- A demonstration runs the real code.
- Material that belongs to the target's makers stays local.
```

## Maps of structure

| Artefact | Made from | Fits |
|---|---|---|
| Part map of a file: a bar with each part to scale, labelled | the part table | containers, images, archives |
| Memory map: address ranges and what lives there, by evidence level | notes, coverage | firmware, cartridges |
| Module map: boxes by folder, sized by bytes, with dependency lines | a module inventory | bundles, apps |
| Byte-class strip: one pixel per byte, coloured as code, data, never executed, unknown | coverage files | firmware and cartridges; shows how much is understood |
| Annotated hex view: each field of a header, record or packet boxed and named | the format description, a capture | any binary layout |
| Trust and boundary map: components, who talks to whom, what each trusts | the overview | apps with services, signed update chains |
| Network map: devices, addresses, services, protocols | discovery data | a device on a local network |

## Maps of behaviour

| Artefact | Made from | Fits |
|---|---|---|
| Sequence of one action: from a key press to the pixels, from "send" to the last byte, from power-on to ready | a trace, or the builder's code | protocols, programs, boot |
| Command table with real examples from a capture beside each command | findings and a capture | protocols |
| Timeline: scenes or states in order with what each needs; an incident with its events | modules, a run, logs | stories, games, diagnoses |
| State or world map: rooms and doors, screens and transitions, a screenshot per node | decoded data, crafted inputs | games, apps |
| Gate table: each hidden feature, its switch, what it reaches, whether it still works | the hunt | apps and sites |
| Reconstruction from logs: each step of a chain of events with the record it is based on | traces, logs | forensic work |

## Things to look at

- **Contact sheet.** Every image, sprite, glyph or sound of the target on one page, grouped as the target groups them. It is cheap, it catches decoder mistakes at once, and it often first makes a target feel known.
- **Screenshot atlas.** One screenshot per room, screen or scene, made by the harness.
- **Difference image or plot.** The original and a rebuild at the same state, and their difference.
- **Layer exploder.** A layered scene pulled apart in depth, each layer switchable.
- **Dated progress log.** Renders, plots or screenshots of each iteration, kept in order. It shows regressions and shows the user where the work stands.

## Things to operate

- **A rebuilt piece beside its data.** A scene, record or packet rendered from a data model, with the model visible and every value linked to its source. Changing a value changes the picture.
- **A parameter playground.** Sliders on the constants of an animation, a filter or an encoder.
- **A live machine.** The target running in the page with its registers, stacks or memory visible, a stepper on real code, and a way to jump to any state.
- **A frame decoder and command builder.** Paste bytes and see each field named; fill a form and get the bytes.
- **A listening or viewing lab.** The original and the rebuild switched on one clock, for the person who gives the final verdict.

## Documents for doing

- **A capture guide or runbook** for the person at the device: numbered steps, exact commands, what to watch, what to report.
- **A reproduction recipe**: how to redo the analysis on the next version of the target.
- **A repair checklist or incident timeline** when the work was a diagnosis.
- **A disclosure draft** (see the security reference).
- **A specification** that someone else could implement from, with its open questions listed.

## A documentation set

A large project outgrows one findings file. Then: numbered topical documents edited in place, an index, a glossary, an errata file (was, now, why), session files that are appended and never edited, and one command that builds all of it into a browsable site. Every claim in a topical document links to its evidence.

## The explainer

The largest artefact is a page that explains the target from the bottom up. What makes one work:

- **It opens with one concrete trace** (what happens when you press a key) before any theory, so the reader has a thread.
- **It is a ladder.** Each rung is one level, in order, and each links to the next: the bytes of the file, the machine, the devices, the program's architecture, the subsystems, the design.
- **The explanation is tied to the running target.** A claim can be checked by poking the live machine on the same page, and the page runs the real code.
- **Every address in the prose links to its place in an annotated listing** with labels, cross references and execution counts.
- **It invites a guess before each measurement**, for a target best understood by small investigations.
- **It ends with how the work was done, what is inferred, what is not known, and what was not examined.**
- **It has a glossary**, and terms are defined before use.

Use the `explainer` skill for the page itself. Material that belongs to the target's makers makes the page private: say whose work it is in a licence file and keep it local.

## Rubric and reviewers

For an artefact that others will read, write the criteria before building and have it reviewed by readers who did not write it.

- A rubric of a few criteria, each with a description of a full score, and a target: it runs; the ladder is complete; the claims are correct and deep; it is explorable; the writing is clear; the visual craft; the evidence is navigable; it is robust and accessible.
- Reviewers of different kinds, each a separate agent with the files and the tools: an expert in the platform; a reverse engineer who spot-checks claims against the target with the tools and reports each as pass or fail with the evidence; a designer who looks at the rendered page; a newcomer who reads from the top and reports where they got lost and which terms came before their definition.
- A reviewer scores only the criteria they could observe. One without a browser cannot score how the page looks.
- Each round returns scores with reasons and the top fixes; the next round first checks whether the earlier fixes were made. Expect several rounds.
- The spot-check reviewer protects correctness: a fixed number of claims checked against the target per round, evidence written down.

## Choosing

Start with the cheapest artefact that shows the whole: a part map, a module map or a contact sheet takes minutes once the inventory exists. Offer the larger ones with a sentence on what each would show, and build the one the user picks.

## Before you report

- The artefact can be regenerated with one command.
- A reviewer who did not write it spot-checked claims against the target.
- It says how the work was done, what is inferred, what is unknown, and what was not examined.
- It was looked at in its rendered form, at the sizes it will be used.
