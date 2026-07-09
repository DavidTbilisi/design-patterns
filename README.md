# GoF Pattern Playground

Interactive learning lab for the 23 GoF design patterns. Core idea: **a pattern
IS its typed edge set** — participants are nodes, relationships are 14 typed
verbs, and checking a design means diffing edge sets (missing / extra /
wrong-verb / reversed).

Grown out of the Neural-OS-Research wiki (see its `wiki/career-mission/gof-design-patterns.md`
for the ingested source material); moved here 2026-07-05 as a standalone project.

**Architecture rework in progress** — see [DESIGN.md](DESIGN.md): the app is
migrating to a semantic-model core (classes/methods/fields/params as typed
objects, relations derived from the model). Done so far: phase 1 (structured
members, parse-once), phase 2 (`buildModel()` + the single `emitJava()`
emitter with semantic op bodies that record their producing edge), and
phase 3 (the 23 canonical patterns are model data in `PATTERN_MODELS` —
the hand-written templates are gone, concrete skins can rename methods,
and `tests/codegen-golden.json` freezes the runtime behavior of all 46
variants), phase 4 (edges are *derived* from the model by recognizers;
wiring is a reversible transform — in the free playground a `delegates`
wire visibly writes the field into the compartment, and deleting the
edge removes it), and phase 5 (member-level checking and sabotage —
Check diffs the structure *inside* the boxes too — plus explain mode:
hover an edge to light up the Java it produces, hover a code line to
light up its edge). **The semantic-model migration is complete.**

## Pieces

- **`pattern-playground.html`** — self-contained, zero-dependency node editor
  (ComfyUI-style). Four modes: free playground, build-from-zero tasks, fix-the-
  sabotage tasks, scenario drill. UML member compartments per participant,
  vertical inheritance routing, per-pattern GoF sequence diagrams in the bottom
  drawer, real-code generation (below), localStorage progress (52 tasks).
  Serve over localhost (`python3 -m http.server`) — `file://` won't do.
  Playground mode: double-click a node header to rename, double-click its
  member compartment to edit methods.

  **Real-code generator (Java).** The bottom drawer emits real, runnable
  Java, not stubs: `CODEGEN` holds per-pattern *building blocks* — one
  complete implementation per role, all 23 patterns — assembled from
  whatever participants are on canvas. Names are parameterized, so toggling
  the concrete-example skin regenerates the code with the concrete classes
  (`MediaPlayer`, `StripeAdapter`, …). A usage demo (`class Main`, emitted
  first so the JDK single-file launcher finds it) unlocks once every
  canonical edge is wired; partial graphs show a `🔒 N edges to go` counter
  instead. A copy button exports the file — save under any name and run
  `java <file>.java` (JDK 11+). All 46 variants — abstract + concrete × 23 —
  are verified to compile and run by `tools/verify_codegen_java.py`.

  **Java builder.** Nodes you author yourself — free playground graphs,
  decoy nodes, or any participant whose member compartment you edit — are
  *compiled* from their UML compartments into real Java. Member lines parse
  as `+ save(): Memento`, `- builder: Builder`, `name[]` (→ `List`),
  trailing `*` (→ `abstract`), `»` usage notes — plain Java syntax
  (`private int count`) works too. The graph fills in the rest:
  `extends`/`implements` clauses come from inheritance edges; `delegates` /
  `wraps` / `aggregates` / `composes` / `notifies` edges become typed fields;
  method bodies are derived from the wired verbs (forwarding, broadcast
  loops, factory returns) with runnable trace stubs elsewhere; missing
  interface obligations are auto-implemented with `@Override`; Client nodes
  become the `class Main` that drives the graph. The result is a complete
  Java file that runs and prints its delegation story.

  Members are authored as *building blocks*: the ＋ button on every node
  (playground mode) opens a structured builder — method / field / usage-note
  tabs with name, type (datalist of Java types + your canvas classes),
  parameter rows, visibility, `static` and `abstract` flags — and each block
  is added as one UML line. Compartments render the blocks distinctly:
  method names, field names, and types are color-coded (matching the code
  drawer), abstract members italic, static underlined. Double-clicking the
  compartment still opens the raw text editor for bulk edits.
- **`tools/pattern_mcp_server.py`** — MCP server (stdio) exposing the same data
  and checkers as 8 tools (`list_patterns`, `get_pattern`, `get_sequence`,
  `check_wiring`, `check_members`, `sabotage`, `quiz_scenario`, `list_verbs`)
  so any MCP client can run drills conversationally. Single source of truth:
  it extracts the data blocks from `pattern-playground.html` at startup via
  node — server and UI cannot drift. Registered project-scope in `.mcp.json`.
- **`tests/pattern-playground.e2e.html`** — zero-dependency e2e suite (39
  tests) driving the real page in an iframe with real PointerEvents.
- **`tools/run_playground_e2e.py`** — headless runner on Playwright
  chromium-headless-shell. `python3 tools/run_playground_e2e.py`, exit 0 = green.
- **`tools/verify_codegen_java.py`** — renders all 46 codegen variants
  (abstract + concrete × 23 patterns) exactly as the UI assembles them,
  executes each with `java <file>.java`, and compares stdout against the
  frozen behavior in `tests/codegen-golden.json`; exit 0 = all compile,
  run, and match. Needs node + a JDK on PATH.

## Setup

```bash
pip install --user mcp playwright
python3 -m playwright install chromium-headless-shell
# node must be on PATH (data extraction)
```

## Content grounding

Intents from the GoF book (GOF-articulo.pdf via the wiki ingest), "lets you
vary" from GoF Table 1.2, recognition triggers from the exam-compression
problem-shape table, confusable-neighbor contrasts from the drill ladder
(State↔Strategy, Adapter↔Decorator/Facade, Factory Method↔Abstract Factory,
Mediator↔Observer).
