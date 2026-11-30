# DESIGN — semantic-model core

Target architecture for the playground rethink, agreed 2026-07-09. The goal:
stop deriving code from strings and heuristics; make a **code-shaped semantic
model the single source of truth** and project everything else from it.

## Why (what creaks today)

1. **Members are strings.** A method is a UML text line (`+ save(): Memento`)
   re-parsed by three consumers (compartment renderer, Java builder, member
   popover). Round-trips are lossy; there is no first-class Method/Field/Param.
2. **Two Java engines.** The 23 hand-written `CODEGEN` templates and the
   edge-driven builder emit Java in different styles, bridged by the
   `customMembers` override. Templates ignore members; the builder ignores
   templates.
3. **Behavior isn't anchored.** A `delegates` edge, the `state` field, and the
   `request()` forwarding body are one concept stored as three unrelated
   things, glued by name-matching heuristics.
4. **The checker only sees edges.** Members are decorative in drills; "did you
   make the factory method `protected abstract`?" is unaskable.

## The core inversion

Today: **edges are stored, code is derived.**
Target: **a code-shaped model is stored, edges are derived.**

Every relationship verb becomes a *transform* (what the wire gesture does to
the model) plus a *recognizer* (how the edge is read back for rendering and
checking). Dragging a `delegates` wire IS a refactoring: it adds the field and
the forwarding body. Deleting the edge un-applies it. Clicking an edge can
highlight the exact Java it produces.

## Model schema

```js
Model = { classes: [Cls] }                    // relations are derived

Cls = {
  id, name: 'Context',                        // renames/skins mutate name…
  role: 'Context',                            // …role stays stable for the checker
  kind: 'class'|'interface'|'abstract'|'client',
  extends: clsRef, implements: [clsRef],      // structural relations live here
  fields:  [{ id, name, type, vis, isStatic, init, note }],
  methods: [{ id, name, params:[{name,type}], ret, vis, isStatic, isAbstract,
              body:[Op], note }],
}

Type = 'void'|'String'|'int'|… | {cls:id} | {list:Type}
  // phase 1 keeps types as strings resolved by name against the canvas;
  // id-refs arrive with patterns-as-models (phase 3)

Op = {call:{on, method, args}} | {create:{cls}} | {broadcast:{over, method}}
   | {setState:{field, to}} | {guardLazy:{field, cls}}
   | {print:expr} | {ret:expr} | {raw:'…'}
  // the body algebra stays SMALL; canonical patterns use typed ops only,
  // `raw` is the free-play escape hatch
```

`note` fields carry the pedagogical comments (`// the hook subclasses fill
in`) — they are the teaching payload of the current templates and must survive
every migration step.

## Verbs as transform + recognizer

| verb | apply = model transform | recognized when |
|---|---|---|
| implements / extends | set class ref | the ref itself |
| delegates | field `T t` + forwarding `call` op | field of type T + call on it |
| wraps | field + ctor injection + forward | same, ctor-injected |
| aggregates / composes | `List<T>` field (+ `add` for composes) | the list field |
| notifies | `List<T>` field + `broadcast` op | broadcast over that field |
| creates | `create` op in a factory method | create op present |
| switches | `setState` op | setState targeting the context field |
| stores | opaque snapshot field | the field |
| iterates | cursor field + `hasNext`/`next` | the pair |
| visits | `visitX` method + accept double-dispatch | the pair |
| requests | call statement in client `main` | the call |

## One emitter

`emitJava(model)` replaces both engines: deterministic layout (`class Main`
first — the JDK single-file launcher runs it), imports as needed, `note` →
trailing comments, ops → statements. Every op has both an *emit* and an
*explain* (which edge/member it realizes) — that powers explain-mode
highlighting. `emitTS` / `emitPython` can walk the same ops later.

## What this unlocks

- **Member-level drills**: "make `step1()` protected abstract", "add the
  missing `undo()`", sabotage that flips a visibility — checked by model diff.
- **Explain mode**: hover an edge → its Java lines light up, and back.
- **Richer skins**: a concrete skin renames methods too
  (`factoryMethod` → `createTransport`) — it's a map over stable ids.

## Invariants (hold at every phase)

- Single self-contained HTML file, zero dependencies, served over localhost.
- All 46 generated variants (abstract + concrete × 23) compile and run under
  `java <file>.java` — enforced by `tools/verify_codegen_java.py`.
- The e2e suite stays green — `tools/run_playground_e2e.py`.
- The MCP server keeps extracting its data blocks from the HTML.
- Pedagogical comments survive as `note` annotations.

## Migration phases

- [x] **Phase 0 — freeze behavior.** e2e suite (32 tests) + 46-variant Java
      runner exist and pass.
- [x] **Phase 1 — structured members.** Member strings are parsed **once** (at
      node creation, text edit, or import); `node.members` holds member
      objects `{raw, kind, name, params:[{name,type}], ret, type, vis,
      isStatic, isAbstract, body, comment}`. The UML line (`raw`) is the
      serialization: regenerated on structured edits, parsed on text edits.
      Renderer, member popover, and Java builder consume objects; plain
      strings are accepted anywhere as import syntax and normalized on first
      touch. Canonical data tables (`MEMBERS`, `EXAMPLES`, kind defaults) stay
      authored as strings and are parsed into caches.
- [x] **Phase 2 — one emitter for free play.** `buildModel()` turns nodes +
      edges + structured members into typed classes whose method bodies are
      semantic ops (`forward`, `broadcast`, `create`, `print`, `ret`, `raw`,
      plus `declare`/`callPrint`/`comment` for main); every derived op and
      edge-implied field records `via: edgeId` — the explain-mode hook.
      `emitJava()`/`emitClass()`/`emitStmt()` are the only model→text path;
      `javaClassText`/`javaProgramText` remain as thin wrappers. Free play,
      pattern-mode extras, and custom participants all emit through the
      model; edges still stored.
- [x] **Phase 3 — patterns as models.** The 23 `CODEGEN` string templates are
      deleted; `PATTERN_MODELS` holds each canonical pattern as model data,
      authored in the same member-line grammar users write (parsed by
      `parseMember` — one grammar everywhere), with bodies as op lists and
      teaching comments as notes. Placeholders `«Role»` / `«lc:Role»` /
      `«#method»` resolve at instantiation, so concrete skins rename classes
      AND methods (`factory-method` skin: `factoryMethod → createTransport`,
      `anOperation → deliver`, `operation → move`). Behavior was frozen
      before the port: `tests/codegen-golden.json` snapshots the stdout of
      all 46 template-era variants, and `tools/verify_codegen_java.py` now
      asserts the model-emitted programs run AND print byte-identical
      output. Parser gained `final`, field `= init`, and generics-aware
      param splitting; emitter gained constructors, `setState`/`guardLazy`
      ops, and Main helper methods along the way.
- [x] **Phase 4 — derive edges.** `edges` is now a derived cache, never the
      source of truth. `applyVerb()` is the wire gesture as a reversible
      model transform: `implements`/`extends` become real `ext`/`impl` refs
      on the node; in the free playground the structural verbs (delegates,
      wraps, aggregates, composes, notifies, stores, iterates) materialize a
      `rel`-tagged field member — the field visibly lands in the compartment
      when you wire, and leaves when you un-wire; task modes and client
      verbs store plain rel records so canonical compartments and drill
      semantics stay untouched. `deriveEdges()` recognizes refs + tagged
      members + rel records back into the edge list, with stable
      `src|verb|dst` ids; `unapplyVerb()` removes exactly what the transform
      added (edge-popover verb changes and flips are unapply+apply). Every
      consumer — renderer, checker, hint, sabotage, codegen, popovers,
      tests — kept its `edges` interface; the truth moved under it.
- [x] **Phase 5 — new drills + explain mode.** `memberFindings()` diffs every
      pattern participant's members against the canonical compartment by
      model (name+kind matched; visibility, abstractness, static-ness
      compared) and feeds the checker — success now requires the structure
      *inside* the boxes too. Random sabotage gained member mutations
      (de-abstract a hook, flip a visibility, delete a member), repaired by
      editing compartments (member editing + the ＋ builder now also work in
      fix mode). Explain mode: hovering an edge highlights the Java lines it
      produces in the drawer (scoped to the source participant's class
      block — inheritance anchors to the declaration line, `creates` to the
      `new` calls, field-borne verbs to the typed field and the calls
      through it), and hovering a code line lights up the edges it realizes.

**The migration is complete.** The single source of truth is the model
(nodes + structured members + refs/rels); edges, Java, compartments,
checks, and drills are all projections of it.

## Blueprint pins (2026-11-29)

The editor builds like Unreal Engine Blueprints: every field and method row
is a pin, and a derived edge carries `pin` — the name of the member row it
was wired from (a `rel`-tagged member is its own pin; rel records store
`{verb, to, pin}`). The pin is what anchors behavior, replacing name
conventions where it exists: `pinField()` makes a field-pin wire use that
declared field (and type it, if untyped), `drives()` makes a method-pin
`creates` / `notifies` wire produce that method's body. Unpinned edges —
every canonical pattern — keep the conventions, so the 46 golden variants
are untouched. Pins filter verbs by kind (`FIELD_VERBS`, `METHOD_VERBS`,
`INHERIT_VERBS`); edge identity stays `src|verb|dst`.

### Method graphs

A method's body is editable as a Blueprint function graph. The graph is
not a second model: its cards are the `Op` algebra, stored on the member
as `m.ops`, and `deriveBody()` returns them before anything else (adding
the default `return` a value-returning method still owes). Precedence for
a body: `m.ops` (authored graph) > `{ … }` in the member line > what the
wires derive > trace stub (`stub: true`, drawn dashed). The first edit
copies the derived body into `m.ops`, so a wire-derived forward becomes an
ordinary card. `canonClass()` decides editability: a node still emitted
from `PATTERN_MODELS` shows that model body read-only.

Flow is one linear chain (list order = execution order); branching and
loops with bodies stay inside `raw` cards. Call arguments are filled
automatically (same-named parameter, `this`, or a default) and are not
editable per pin yet.

## Code mode — the model, read from Java (2026-11-29)

The inverse projection: text → model. `parseJava()` is a lenient reader
(types, extends/implements, fields, method signatures, bodies kept as
text), `codeRelations()` reduces a program to five structural facts —
`isa`, `has1`, `hasN`, `makes`, `uses` — and `runCode()` builds ordinary
nodes from them (`ext` / `impl` refs + rel records), so the renderer,
pins and derived edges are the same ones every other mode uses. The canvas
is read-only there: the code is the source of truth.

Recognition (`matchPattern`) is a small subgraph search: which class could
play which role. A pattern's shape is not a hand-written table — it is
`patternShape(p)`, the same parser run over the pattern's canonical
program. Spec edges found there are *required*; the program's remaining
relations and the client's wires only *rank*. Roles the pattern keeps
apart (no inheritance between them) must be apart in the user's code.
Two small hand tables remain: `OPTIONAL` (the second observer / strategy /
subclass, the third colleague) and `GUARD` (what five facts cannot see:
Singleton's static self-reference, Template Method's abstract steps).

### Three languages, one reader contract (2026-11-30)

Python and C++ did not get their own pipeline. `PARSERS[lang]` all return
the `parseJava()` shape, and the two new readers translate while reading,
so `codeRelations()`, `patternShape()`, `matchPattern()` and the renderer
are untouched: types UML-style (`T`, `List<T>`), constructions spelled
`new T(` in `code`, loose top-level code as a `client` class named `main`,
kinds settled afterwards by `settleKinds()` (all methods blank →
interface, some → abstract; an interface base is `impl`, any other `ext`).
Pattern shapes still come from the canonical *Java* programs — the shape
is language-neutral once it is five facts.

Python's missing types are inferred in a fixed order: type hint → the
assigned expression (a literal, a constructor call, a typed parameter) →
the name (`door_state` ↔ `DoorState`) → duck typing (the one topmost class
defining every method called on the value). A field with a concrete type
is widened to the ancestor through which it is actually used. Classes with
no common base stay unrelated — there is nothing in the text to relate
them. `guessLang()` counts marks only one language has and switches the
editor when one language clearly leads; a tie changes nothing.

## Decisions taken

- **Edge-first gestures stay.** The "a pattern IS its typed edge set" pedagogy
  is the product; wires become refactoring transforms rather than going
  member-first.
- **Typed-ops discipline (refined in phase 3).** Ops that realize an *edge*
  (`forward`, `create`, `broadcast`, `setState`, `guardLazy`) must be typed —
  that is what explain-mode and the phase-4 recognizers anchor to. Bespoke
  statements that anchor to no edge (string building, guards, prints) may be
  `raw` even in canonical patterns; a fully-typed statement algebra would
  explode the op set for zero anchoring value.
- **Skins may rename methods** from phase 3 (stable-id maps make it cheap).
- **Progress compatibility.** Existing localStorage task progress keeps its
  key and shape; new drill types extend it additively.
