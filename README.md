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
  in the style of Unreal Engine Blueprints. Six modes: free playground, build-from-zero tasks, fix-the-
  sabotage tasks, scenario drill, Code, Jigsaw. UML member compartments per participant,
  vertical inheritance routing, per-pattern GoF sequence diagrams in the bottom
  drawer, real-code generation (below), localStorage progress (98 tasks).
  Serve over localhost (`python3 -m http.server`) — `file://` won't do.
  Playground mode: double-click a node header to rename, double-click its
  member compartment to edit methods.

  **Blueprint-style building.** Right-click the canvas for a searchable
  action menu: the generic node kinds, every pattern's participants, and
  each whole pattern as a one-click stamp that lands next to what is already
  there (build/fix tasks list only that task's participants). Every field
  row (●) and method row (▷) is a pin of its own: drag it to a node and the
  verb list is filtered to what that pin can carry — references for fields,
  actions for methods, `implements`/`extends` for the top pin; the node's
  own pin still offers all 14. Drop a wire on empty space and the menu
  spawns the node it connects to. Wires leave from the member that realizes
  them, and the Java follows the pin instead of guessing by name: a field
  pin's wire is carried by that field, a method pin's `creates` / `notifies`
  wire drives that method's body.

  **Method graphs.** Double-click a method (playground) and the canvas
  becomes that method's body as a Blueprint function graph: an entry card,
  then action cards chained left to right by white execution pins.
  Right-click for the actions that make sense *here* — calls on the class's
  fields, the method's parameters and `this`; `For Each` over list fields;
  `return new …`; field assignment — or just type: plain text becomes a
  print, anything that looks like code becomes a Java statement. Drag a ▷
  pin to insert after that card, Del removes the selected one, Esc goes
  back. The cards are the emitter's own op algebra stored on the method, so
  the Java drawer rewrites the method (highlighted) with every edit. In a
  loaded reference, a canonical participant's methods open read-only and
  show the pattern model's real body. Double-clicking a field or note row
  still edits the compartment as text; so does "edit all members as text"
  in the ＋ builder.

  **Explained from zero.** Nothing assumes you already know what a pattern
  or SOLID is. `? Guide` (header, or the card in the playground side panel)
  opens a plain-words walkthrough: what a design pattern is, the four kinds
  of box, how to read a member line, each of the 14 wires as a sentence with
  one line of Java, the five SOLID rules with the smell each one fixes and
  the patterns that show it, all 23 patterns in one sentence each (click to
  load), and how to learn with the four modes. Every pattern card now leads
  with **In plain words** (an everyday analogy) and **Without it** (the pain
  it removes) before the textbook definition, and ends with its SOLID
  letters and why. Verb lists show what the relationship would mean for the
  two nodes being wired ("Boss keeps a reference to Worker and hands the
  work over to it") with a line of Java; wires, title bars and pins carry
  the same explanations as tooltips. All of it is rendered from data tables
  (`VERB_PLAIN`, `SOLID`, `PLAIN`, `KINDS.*.plain`) next to the pattern
  specs.

  **SOLID, told several ways.** One wording never lands for everybody, so
  each of the five rules is told five ways from the `SOLID` table: the rule
  (`plain`), an everyday picture with no code in it (`life` — the cook, the
  waiter and the cashier; the taxi driver who "does not do left turns"), a
  question to put to your own code (`ask`), what breaking it looks like
  (`smell`) and the common misreading (`not` — S is not "one method per
  class", D is not "never use `new`"). The Guide shows all five plus the
  Java before and after, and links each rule to its jigsaw and its drill;
  a rule's jigsaw board has the same text under "Say it another way".

  **Which rule is broken?** The Scenario drill tab has a second drill:
  15 short Java programs (`SOLID_DRILL`, three per rule) fill the canvas
  one at a time, and the five rules — each with its one-sentence meaning —
  are the choices. Every program compiles and breaks one rule. A wrong pick
  is answered with the question *that* rule would have asked, then the
  right rule and why; either way the page adds the way out and the rule
  told all five ways. L and I are kept apart on purpose: the L programs are
  a child class changing what its parent already does, the I programs an
  interface asking for too much.

  **Change request — the pain before the pattern.** A third drill in the
  same tab (`PAIN`; a trial with Strategy, Observer and State). It shows a
  working program written *without* the pattern, then one small request
  ("add a third way to ship"). The learner marks every place that would
  have to be opened and checks: a missed place is shown as the bug that
  would have shipped, a place marked for nothing as code that had to be
  read for nothing. Only then does the pattern get its name: the same
  request as one new class, the rest of the program untouched, and the
  price of the pattern in one line. A pattern card's "Without it" line
  links to its request. Each before/after pair compiles and prints the same.

  **Code — write simple Java, Python or C++, see it as a picture.** The
  bottom drawer becomes a syntax-highlighted editor; the canvas redraws as
  you type. Pick the language on the drawer's bar, or just paste: text that
  is clearly another language switches the picker by itself, and each
  language keeps its own text. Every class or
  interface is a box, `implements` / `extends`, fields, `new` and mentions
  become wires (a field → "delegates to", a list or two fields of one type →
  "aggregates" / "composes", `new` → "creates"). The parser is deliberately
  lenient — signatures matter, bodies may be empty, half-written code never
  breaks the picture. The shape is then compared with the 23 patterns and
  the side panel says what it looks like: who plays which role, how many
  wires of the pattern are there, what the textbook version also has, the
  plain words, SOLID letters and the confusable neighbor. Recognised
  classes are tagged "plays Context" on the box, take the textbook layout
  and get the pattern's own verbs on their wires ("switches behavior",
  "notifies"). *Load reference…* drops a textbook program into the editor
  to change; your code is kept in the browser.

  Three readers, one picture. `parsePython()` and `parseCpp()` return what
  `parseJava()` returns — classes, kinds, fields, method signatures, body
  text — already translated: types are written UML-style (`Observer`,
  `List<Observer>`, whether that was `list[Observer]` or
  `std::vector<std::shared_ptr<Observer>>`), every construction is spelled
  `new T(` (Python's `T()`, C++'s `make_unique<T>()` and `T name;`), and
  the code outside the classes — module-level Python, C++ `main()` and free
  functions — becomes a client box called `main`. Kinds are worked out
  rather than declared: all methods blank (`@abstractmethod`,
  `raise NotImplementedError`, a `pass` body some subclass overrides, C++
  `= 0`) is an interface, some blank is abstract. C++ method bodies written
  outside the class (`Door::push() { … }`) are credited to their class.
  Python has no declared types, so a type hint wins; without one the type
  is guessed from the name (`engine` → `Engine`, `listeners` →
  `Listener`), then from the methods called on the value (the topmost
  class that defines them all), and a field set to `Closed()` but used as
  `self.state.push()` is widened to the base that defines `push`. The same
  Strategy program in the three languages gives the same boxes, wires and
  recognition — that is a test.

  Recognition is by shape, not intent. Each pattern's shape is read off its
  own canonical program with the same parser (so the two cannot disagree):
  the spec's wires are required, the program's other relations only rank —
  that is what separates State from Strategy (remove the states' calls back
  into the context and the same classes read as Strategy). Composite and
  Interpreter are the same shape in code and are both offered. All 23
  canonical programs are read back as their own pattern.

  **Jigsaw.** The five SOLID rules and all 23 patterns as jigsaw boards —
  28 in one list. A piece is
  a class; a *socket* (a hole in its right edge) is something it needs — an
  interface; a *tab* (a knob on its left edge) is what it is. Shape = type:
  round, square and triangular connectors are three different interfaces,
  and a tab only clicks into a socket of its own shape. Each rule is then
  something you can feel while dragging pieces:
  **S** — one piece with three tabs fills `ReportJob`, but you cannot swap
  its sender without pulling out all three jobs; **O** — discounts chain
  onto `Checkout`'s open socket while the jagged "if/else patch" fits
  nowhere; **L** — the Penguin whose `fly()` throws has a clipped tab that
  no `Bird` socket takes; **I** — one wide slot (a fat interface) demands
  every tab at once, three small sockets take the simple devices; **D** —
  the old `OrderService` has its database welded on with `new`, the new one
  has a `Database` socket that takes the fake. A piece that breaks the rule
  bounces back and says why; solving a board shows the lesson and swaps the
  Java drawer from the smelly "before" to the "after" you assembled.
  Boards are data (`SOLID_PUZZLES`: pieces, tabs, sockets, goal, lessons).

  The 23 pattern boards use the same pieces, with one twist: an interface
  is not a piece but a *shape*. So each pattern becomes a silhouette you
  assemble — Adapter is a piece with a different shape on each side,
  Decorator and Chain are lines of same-shaped tab-and-socket pieces,
  Composite and Interpreter are trees, Strategy and State are one socket
  with interchangeable pieces, Observer a row of identical sockets, Mediator
  a star, Facade one tab in front of many sockets, Template Method a parent
  with blank steps that a subclass fills all at once, Singleton one piece in
  every socket. Pieces that break the pattern bounce with the reason (the
  vendor SDK does not fit the client, a second Singleton is refused, a
  subclass that implements one step of two "does not compile"). A solved
  board shows what its shape means, the pain the pattern removes, its SOLID
  letters, the canonical runnable Java in the drawer, and a link to the
  same pattern as a class graph. Boards are the compact `JIGSAW` table
  (role, tabs, sockets), with names and examples taken from the pattern
  specs.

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
- **`tests/pattern-playground.e2e.html`** — zero-dependency e2e suite (74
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
