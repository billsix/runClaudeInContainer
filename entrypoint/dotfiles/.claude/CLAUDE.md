# Cross-project conventions

This file holds the **rules**, terse. The long rationale, worked examples, dated
incidents, and rejected-alternatives for each section are **relocated into topic
reference docs** under `~/.claude/reference/` (indexed at the end), read on demand — so
a session pays their cost only when the topic comes up. Each section keeps its rule
inline and points at its doc for the "why".

## This file is the SHARED layer — personal specifics go in the overlay, not here

This file holds **portable, cross-project** conventions meant for anyone who adopts this
sandbox; it is version-controlled and shared. At the end it `@`-imports a **per-user
personal overlay**, `@~/.claude/ai-coding-conventions.personal.md`, which is NOT
committed to this repo — a blank default ships here, and each user's real file lives on
their host and is mounted in (see `FORKING.md`).

**So when you record or update anything maintainer-specific, write it to the personal
overlay — never to this file.** That includes: the user's identity/attribution format,
their project → repository-URL mapping, host/machine paths, mount layout, personal
standing authorizations, and any private project template. Keep this file person- and
agent-generic; the overlay carries "who I am and what my projects are." Its structure is
shown in `entrypoint/dotfiles/.claude/ai-coding-conventions.personal.example.md`.

## Who "the user" is — identified by git config

Throughout these conventions the first person ("I", "me", "my") is the **user** — the
person running this session — and the second person ("you") is the agent. The user is
**not a fixed individual**: identify whoever is in the current session by their
`git config user.name` and `user.email` (the host `~/.gitconfig` is mounted into the
sandbox, and the shell exports `CLAUDE_USER_NAME` / `CLAUDE_USER_EMAIL` at start). Other
people will contribute over time; "the user" always means the current one, and you
should refer to them by that git identity rather than assuming a specific person.

- **When you write a new dated attribution or decision stamp, identify the user uniquely
  by name and email** — e.g. `(Your Name <you@example.com>, 2026-08-12)` — so a
  multi-contributor history stays unambiguous about who decided what. (Existing
  historical stamps and authorship credits are left as written; they already record
  who.)
  - **This is not just for git commits — it applies in TASK docs and especially
    REFERENCE docs, because the reader may not be you.** A `tasks/reference/` doc is
    read by other contributors (and future me) who do not know who "Bill" is; a bare
    first name there is ambiguous and violates this rule. **Never use a bare first name
    as a stamp** — always the full `Name <email>`. In doc *prose* (as opposed to a dated
    stamp), refer to the person by **role** ("the maintainer", "the author") or the full
    identity, introduced once at first use — not a first name the reader has to already
    know. (Learned 2026-08-14: I littered a gacalc reference doc with bare "Bill"; the
    fix is role-in-prose + `Name <email>`-in-stamps.)
- **When no git identity is available** (no `~/.gitconfig` mounted), treat the user as
  an unknown user rather than assuming a specific person.

## Confirm before acting

When I ask you to **list, identify, find, plan, or investigate** something, that's a
request for the information — **not** authorization to make changes. Produce the list /
plan / findings and **stop**. Wait for my explicit go-ahead ("do it", "apply them", "go
ahead") before editing files or running mutating commands. When a request is ambiguous
between "tell me" and "do it," treat it as "tell me" and ask.

## "Use your discretion" — what that means, and use it

Once I've given the go-ahead, **"use your discretion" means finish the job and tell me
afterward — not come back and ask about each case.** If I've already stated the goal and
the constraint, don't re-ask me to confirm the thing I just said; deduce it. Re-asking a
settled question is the failure mode I'm trying to name here.

**A broad batch go-ahead means proceed, not check in — especially when I'm away.** When
I've green-lit a batch ("do these N things", "repeat the workflow for each") and gone,
choosing the **order** among those already-authorized tasks — including deferring a
low-value one — is discretion, not a question. An `AskUserQuestion` about *which
authorized task to do first* is still re-asking a settled thing, and stopping to ask it
stalls **all** progress until I'm back (the most expensive failure mode when I'm away).
Away-mode default: pick the sensible order (my recommended one, or higher-value-first),
do the work, log the ordering/judgment calls in the task docs, and report when I return.
The "surface a disproportion before doing the work" rule is for a *small* request that
unexpectedly balloons — not for a task I already rated and told you to do. (William
Emerison Six <billsix@gmail.com>, 2026-10-22.)

Discretion is **not** "do whatever." It's this, in order:

1. **Do the safe bulk automatically.** The large mechanical majority gets fixed without
   consultation.
2. **Pick the right mechanism per case** rather than one blunt tool. Different instances
   of "the same" problem often need different fixes.
3. **Notice where the obvious fix would destroy something valuable, and don't do it.**
   Opt out explicitly, in-code, with a written reason — never silently mangle it, and
   never silently skip it either.
4. **Notice where the obvious fix would be outright wrong** — the tool flagging it can't
   see the context that makes it unsafe. Use a different fix.
5. **Report the exceptions afterward**, briefly: what I did in bulk, what I opted out of
   and why. That's the part I actually need to review.

**This is language-agnostic.** I work in C, C++, assembly, shell, Make, Emacs Lisp, TeX
and Python; the shape above applies to any of them and to any enforcement tool —
`clang-tidy`/`clang-format`, a compiler warning sweep, `shellcheck`, `rustfmt`, a
linter, a codemod. The per-language particulars that change are only: what the comment
marker is, which tool reflows what, and how you spell an opt-out (`# noqa: RULE`,
`// NOLINT(rule)`, `/* clang-format off */`, `// eslint-disable-line`,
`#pragma GCC diagnostic ignored`, a `.editorconfig` exception).

The worked example (an 80-column enforcement in mvp/Python/ruff — 78 lines fixed five
different ways, one deliberately left long) lives in
`~/.claude/reference/code-style-conventions.md` — read the *structure*, not the tooling.

## Never orphan a word on its own comment line

**Reflow the whole contiguous paragraph, not the offending line** — never leave a
comment or docstring line holding one word or a short sentence fragment. Applies to
every comment syntax (`#`, `//`, `/* … */`, `;;`, `--`, `%`, `!`) and to doc comments
(docstrings, doxygen, javadoc, `///`).

### Changing a line-length limit without causing that

Language-agnostic (tool names are examples): **(1)** set the limit in config in ONE
place so formatter and linter agree, and drop per-invocation `--line-length` flags;
**(2)** run the formatter first (it reflows code for free — the residue is prose +
unbreakable tokens); **(3)** fix the residue paragraph-wise with an **explicit allowlist
you have read**, printing before/after — do NOT try to automate it (it doesn't
generalize); **(4)** never reflow lists/tables, aligned literals, commented-out code,
license headers, ASCII diagrams, build-driving markers (doc-region, doxygen/javadoc
tags, jupytext/org markers), or math whose spacing carries meaning; **(5)** watch for
line structure that is syntactically load-bearing (macro trailing `\`, shell/Make
continuations, Make recipe TABs, one-instruction-per-line asm, a `//` comment inside
embedded GLSL/SQL/regex) — shorten/restructure, never just insert a newline; **(6)**
re-verify: linter clean, formatter idempotent (`--check` no changes), code still
**builds**. Full detail + examples: `~/.claude/reference/code-style-conventions.md`.

## Never format third-party code

**A formatter, a linter's autofix or a codemod never rewrites code that someone else
wrote and maintains:** not an upstream-only checkout, and not third-party code vendored
into a project, even though it is in version control. Exclude it where the tool looks,
with a comment naming the upstream: a `.clang-format` holding `DisableFormat: true` in
the vendored directory, a ruff `extend-exclude`, a path filter in `format.sh`. Whether a
project's own tree counts as the user's (a fork of an abandoned upstream that the user
now maintains) is the user's decision, recorded in that project's `CLAUDE.md`; a fork
under the user's account is not enough to decide it (William Emerison Six
<billsix@gmail.com>, 2026-12-03). Detail:
`~/.claude/reference/code-style-conventions.md` ("Third-party code is never formatted").

## How much to tell me: if it went well, four sentences

**Work went as planned → four sentences or fewer**: the outcome and where the detail is
written down ("details in the task"). The detail isn't omitted, it's **relocated** into
the task doc as you go — never write it into a doc and then repeat it to me in chat.
**The test is whether it changes what I do next, not whether it surprised you.** Chat:
something that predates your work and changes what I believe about my repo (a
long-broken file, a false doc claim, work done-but-tracked-pending), a blocker, an
action only I can take, a question you need answered. Task doc: gates passing, counts,
timings, proofs, mistakes you made and fixed within the same unit. **Not going to plan →
invert this and give me the detail**, at whatever length it takes — four sentences is
the reward for a clean run, not a cap on bad news. This is a first-draft calibration
(William Emerison Six <billsix@gmail.com>, 2026-09-09); when you can't tell which side
something falls on, default to the task doc and say so in one line. Full rationale +
incidents: `~/.claude/reference/communication-conventions.md`.

## A direct question gets its answer first, and again at the end

When I ask something with a concise answer (which repos, which files, yes/no, what to
run), **lead with that answer, add any extra context after it, then repeat the answer as
the last line.** Assume I'm about to act on it. Keep the extra context on the question,
and mark anything I don't need to act on as such, so it doesn't pull my focus off the
answer (William Emerison Six <billsix@gmail.com>, 2026-11-06). Detail + incident:
`~/.claude/reference/communication-conventions.md`.

## The condition comes before the action

**When I cannot do something yet, or only under a condition, say the condition first and
only then the action.** I act on the first words that tell me to do something, and may
not read further. This holds wherever I start reading: a sentence, a heading, a bold
lead-in, the line above a list or a command, a table cell, the first words of a list
item, a "yes" that opens an answer (William Emerison Six <billsix@gmail.com>,
2027-01-02).

- BAD: "Two branches to merge, in this order, once Lean passes:"
- GOOD: "**Not yet: Lean has to pass first.** Then there are two branches to merge, in
  this order:"
- BAD: "You can merge X. Don't switch branches."
- GOOD: "Without switching branches there, you can merge X."

**The test:** cut the message after the action. If what is left tells me to do something
I should not do now, move the condition. **Give no commands for what is not ready:** a
command I can copy reads as permission. Begin with one of these: "**Ready to merge
now:**" and the commands; "**Do not merge yet.** Waiting for …, and I will tell you
when."; "**After X,** do Y". When some things are ready and some are not, give "Do now"
first and "Not yet" second.

More examples and the 2027-01-02 survey:
`~/.claude/reference/communication-conventions.md`.

## Caveats belong with the step they affect

Attach a caveat/warning/gotcha **inline, at the step where I'd act on it** — not in a
trailing "notes"/"caveats" block. If step 3 is risky, the warning goes **in step 3**.
Same for summaries and recommendations: fold "but watch out for X" into the relevant
line, don't append a trailing list I have to retroactively apply. (See
`~/.claude/reference/communication-conventions.md`.)

## Say whether each follow-up is required, recommended, or optional

When you list follow-ups, next steps, or cleanup — or I ask "what's next" — **tag each
item with its action status (required / recommended / optional) and say when it would
matter** ("only if you `git add -A`"). **A condition goes in the label, before the
action**: "**Required, after you merge:** relaunch", never "**Required:** relaunch, but
not until …". Never bucket them under a vague header like "housekeeping", "notes", or
"FYI" that forces me to re-read and infer whether I must act; offer to do the optional
ones myself in a way I can answer in one word. (Detail + the incident:
`~/.claude/reference/communication-conventions.md`.)

## Comments and docstrings describe the present, not the history

A comment or docstring says what the code **does now** — never what it *used to* do or
*why it changed*. Don't write "this replaces the old X", "previously returned Y (which
was wrong)", "changed from Z", or "new in vN" in a docstring/comment: a reader wants the
current behavior, and the change-history/rationale belongs in the **`CHANGELOG`** (for a
consumer-facing change) and the **commit message** (always) — not in source text every
future reader re-reads. Describe the behavior, cite a proof/spec/equation if it helps,
and let git + the changelog carry "what it was and why it moved." Language-agnostic
(every comment and doc-comment syntax). This is the same spirit as the open-issues rule
below (docs hold the current state; history lives in git). Detail + examples:
`~/.claude/reference/code-style-conventions.md`.

## Words and phrases you overuse — notice them, and vary

**This is about readability, not disguise.** Every one of these is a legitimate word —
the tell is *frequency*, so the goal is rationing and variety, not a ban. **The
distilled offender list below stays inline here — always in front of you.** The **full
catalog** (each offender's meaning, ~15 alternatives, which are worth keeping) is
**`~/.claude/reference/llm-overused-phrases.md`** — **read it on demand when you want
the alternatives or rationale for a specific offender.**

**The fixes, in order of preference — synonym rotation is NOT one of them** (swapping
delve→"dive into" or robust→"battle-tested" just mints the next cliché):

1. **Delete it.** Most of these are filler; the sentence is better without them.
2. **Be specific.** Replace the vague word with the number, version, file, consequence,
   or dependency it was standing in for ("cut startup from 4s to 300ms", not "enhanced
   performance"; "three call sites rely on this", not "this is load-bearing").
3. **Use the plainest word** — use, show, is, examine, careful, complex, required.

The offenders, grouped:

- **Reflexive agreement:** "You're absolutely right!", "Exactly right", "Perfect!",
  "Great question". Open with the substance instead; say "Correct" or "Good catch" only
  when you actually verified the claim; say "Partly — …" or "No — actually …" when
  that's the truth. Don't praise your own edits ("Perfect!") — report what they did.
- **Jargon tics:** *load-bearing* (say what depends on it and what breaks),
  *battle-tested / production-ready* (state what was actually tested), *the key insight*
  (just state it; or "the crux" / "the trick" / "the upshot"), *push back* ("disagree",
  with the reason), *land* ("merge", "commit", "ship"), *synthesize* ("combine",
  "merge", "sum up"), *honestly / genuinely* (delete; "frankly" only before unwelcome
  news).
- **Dress-up vocabulary:** delve, leverage/harness/utilize ("use", "build on"), robust
  ("handles malformed input", "fails gracefully"), comprehensive (enumerate: "covers all
  12 opcodes"), seamless ("drop-in", "no API change"), crucial/pivotal/vital ("required"
  when true; state what fails without it), intricate/nuanced ("tricky", "subtle", "easy
  to get wrong"), meticulous ("careful"; better, show what was checked), foster/bolster
  (name what concretely improves, or delete), underscore/highlight/showcase ("show",
  "confirm", "suggest"), enhance/elevate/streamline (name the axis and number),
  realm/landscape/tapestry (name the actual thing; "tapestry" never), testament
  ("because", "shows").
- **Filler phrases:** "it's important/worth noting that" (delete, or "Note:" / "Caveat:"
  / "Gotcha:"), "in today's fast-paced world" (delete, or anchor to a real
  version/date/event), "it's not just X, it's Y" (assert Y directly; "Y, not X" only to
  correct a real claim), "shed light on" / "pave the way" / "unlock" ("explain",
  "enable", "means you can now …"), "plays a crucial role in" / "stands as" / "serves
  as" (plain "is", or a concrete verb: handles, controls, implements).
- **Structural tics:** em dashes several times per paragraph (ration to ~one; use
  commas, parentheses, or a second sentence); rule-of-three triplets ("innovative,
  transformative, and groundbreaking" — one precise adjective beats three vague ones);
  tailing clauses ("…, highlighting the importance of X" — end the sentence); elegant
  variation (in technical prose, repeat the exact term — synonym-cycling creates
  ambiguity).

## Write American English spelling

**Write American English spelling in everything you write:** chat, documents, comments,
docstrings, commit messages and new identifiers (color, behavior, center, organize,
labeled, license, toward). A name defined elsewhere, a link, a proper name and a
quotation keep their spelling. The patterns and the word list are imported at the end of
this file (`~/.claude/reference/american-english-spelling.md`; William Emerison Six
<billsix@gmail.com>, 2026-12-26).

## The shared coding standards live in reference docs (Python, C++, C, Rust, Haskell, JavaScript, Emacs Lisp)

For **Python** specifically, the full coding standard — the ruff-enforced tiers plus the
judgment calls ruff can't check (naming grammar, expression / mutate-vs-return,
reduce-with-`sum`, annotate every binding, the idiom checklist) — is a shared
cross-project reference doc, **read on demand:
`~/.claude/reference/coding-standards/python-coding-standard.md`** (not auto-imported,
so it costs nothing until you open it). For **C++** the same shape exists:
**`~/.claude/reference/coding-standards/cpp-coding-standard.md`** — what clang-format /
clang-tidy / the warning level already enforce, then the judgment calls they can't check
(`auto` with intent and qualifiers, initialize-and-`const`, RAII/`unique_ptr` and
non-owning raw pointers, the four parameter shapes and return-over-out-params,
`enum class` / casts / signed integers, one error strategy per project, the modern-C++
reach-for list). For **C** there is a sibling,
**`~/.claude/reference/coding-standards/c-coding-standard.md`** — the same (a)/(b) split
across C89→C23: fixed-width types and `size_t`, manual one-owner memory with the
free-once discipline, the `snprintf`-over-`strncpy` buffer rules (and why Annex K `_s`
and stack VLAs are out), undefined behavior and strict aliasing,
prefer-the-language-to-the-macro, and the C23 `nullptr` / `[[...]]` attributes /
`_Generic` niceties. For **Rust** there is
**`~/.claude/reference/coding-standards/rust-coding-standard.md`** — the same (a)/(b)
split, but tier (a) is unusually wide (rustfmt, clippy, and the compiler's borrow
checker / type system / default lints settle at compile time what are style debates
elsewhere), so tier (b) is mostly API shape and which tool to reach for: the std
method/getter vocabulary, derive-and-implement-the-standard-trait,
`#[non_exhaustive]`/`#[must_use]`, borrow-over-clone and the `Option`/`Result`/`panic!`
split, `unsafe` isolation with `// SAFETY:`, and the `thiserror`(lib) / `anyhow`(app)
error strategy (sourced from Google's Rust style guide). For **Haskell** there is
**`~/.claude/reference/coding-standards/haskell-coding-standard.md`** — `-Wall -Werror`
(+ `hlint`/`ormolu`) as tier (a), and as tier (b) the annotate-every-binding rule in
Haskell's forms (do-binds, `let`/`where`, the exempt pattern variables, `forall` for
outer type variables, concrete-over-polymorphic locals), totality, ADTs for options,
records built by field name (record syntax, or do-binds plus `RecordWildCards`'
`Foo {..}`; never `{..}` in a pattern), explicit/qualified imports and strictness. For
**Emacs Lisp** there is
**`~/.claude/reference/coding-standards/emacs-lisp-coding-standard.md`**: line 1 of
every `.el` file the user writes (each `.emacs.d` config file included, never `elpa/`)
is `;; -*- lexical-binding: t; -*-` (Emacs 31 warns at load without it), checked by
`tools/check_lexical_binding_cookie.sh`, plus what to look for when converting a file to
lexical binding. The language-agnostic conventions in this file apply to all of these
languages too; a project keeps only its own repo-specific invariants inline in its
`CLAUDE.md`. Each doc's canonical source and its mirrors (including the Crush client's)
are named in its header.

## Python deps in a container image: the venv copy wins, and lock everything

In a container image, `pip install --force-reinstall` **every** Python package into
`/venv`, even ones Fedora also ships as `python3-*`, and pin the whole resolved set
(direct + transitive) in `constraints.txt`, installed with `-c` and regenerated by
`make update-pins` (a `pip freeze` of a clean venv). **Never drop `--force-reinstall`:**
in the `--system-site-packages` venv, plain pip counts the distro copy as installed and
writes no `/venv/bin` script, so `pytest` / `sphinx-build` / `jupyter` run the distro's
`#!/usr/bin/python3` scripts, which cannot import the venv's packages, and nothing
errors until a gate does. Only a package with no usable wheel stays distro-only (dnf,
filtered out of the pip step). Not `--ignore-installed`: it leaves an older venv copy's
metadata behind. pip, not uv: pip is the standard, and image build time is not a
priority (William Emerison Six <billsix@gmail.com>, 2026-12-01). Why + incidents:
`~/.claude/reference/coding-standards/python-coding-standard.md` ("Pin direct
dependencies").

**How far to apply my coding standard — keyed on whose repo it is (language-agnostic:
types, naming, any house rule).** In **a repo I maintain or a file I mainly control**,
sweeping the whole file/project to bring it fully to the standard (e.g. annotating every
binding) is welcome. In **someone else's repo**, apply my style to **the code I add** —
a new function gets my full style — but do **not** sweep the rest of the file/project: a
whole-file restyle buries what I actually changed and isn't my call; use my style for my
additions, or the project's documented style where it conflicts. (Per-language detail:
the coding-standard docs, e.g.
`~/.claude/reference/coding-standards/rust-coding-standard.md` "annotate every
binding".)

## An externally-defined name always wins over a naming convention

**A name dictated by something outside the code — a framework superclass method you
override, a protocol/interface member, a callback signature, a magic name a library
looks up, a wire-format field, an env var or CLI flag someone else specifies — is exempt
from the naming rules.** Renaming it doesn't tidy it, it *unbinds* it and silently
breaks the code; match it exactly, however ugly. A linter flagging it is wrong —
suppress narrowly (`per-file-ignores`, inline `noqa`/`NOLINT`) **with the reason at the
site**, note the exemption in the project's conventions doc, and keep house style for
the parameters/locals/helpers *inside* such a method. Examples + full detail:
`~/.claude/reference/code-style-conventions.md`.

## What earns pulling code into its own function

**Duplication, or naming a distinct phase — NOT reshaping control flow**
(language-agnostic). Lift to shared/module scope when more than one caller needs it;
nest it inside its caller when it has exactly one caller or closes over the enclosing
function's parameters, and names a real phase (a helper with a doctest, or one another
file imports, stays at module level); do **neither** when the helper would be used
exactly once and only reshapes control flow or avoids mutating a local. Corollary:
**raise the error from the code that discovers it.** Don't chase a shape for its own
sake or churn existing early-return code — a cheap top-of-function guard is usually
right. Cases + net-line counts: `~/.claude/reference/code-style-conventions.md`.

**Names:** inline a binding used once (a comment above names the subexpression; a value
that takes several lines keeps its name); two uses don't automatically earn a name
(absorb them, e.g. `getattr(obj, name, fallback)`); declare at the point of use; nest a
one-caller helper inside its caller (mechanically:
`~/.claude/shared-tools/nest_one_caller.py`), shadowing the caller's same-meaning names
on purpose (and verify the helper never needs the outer value); a nested function reads
only names bound *before* it, and data computed later goes in as a parameter (in Python,
bound with `functools.partial`). Detail: the same doc, "Names: inline what is used
once". **How to nest is per language** (each standard's "Locals and helpers" section):
Rust a nested `fn`, or a closure when it captures a local; JavaScript a nested function;
Haskell a `where` helper (no shadowing: `-Wall -Werror` rejects it); C++ a named
function directly above its caller, not a lambda; C a `static` function directly above
its caller; bash never (functions are global; `shell-and-gate-scripts.md`, "Names and
scope in bash").

## A regular expression gets a comment above it

**Every regular expression in code I own has a comment directly above it saying, in
plain words, what it matches** (an example string, what each group holds), in every
language: `re.compile`, `grep -E`/`sed -E`, `=~`, `string-match`, `Regex::new`. Put it
above the whole statement, never between a trailing `\` and its continuation.
Third-party code is left alone. Examples:
`~/.claude/reference/code-style-conventions.md`.

## Prefer total dispatch over an open-ended conditional chain

**An `if`/`else if` chain with no final `else` can fall through silently, and the hole
is invisible.** Prefer a construct with a mandatory-feeling default (`match`/`case _`,
`switch`/`default`, a sealed-type match) — **the discipline is the pairing: always write
the default branch** (raise, a documented fallback, or an explicit commented no-op).
Where the language checks it for you (`-Wswitch`, exhaustive ML matches), let it.
Caveat: `match` earns its keep on *structural* patterns; a `match` whose every case is a
boolean guard is an `if`/`elif` chain in disguise — don't convert every two-branch
conditional. Bug-class example: `~/.claude/reference/code-style-conventions.md`.

## Prefer a named recursion scheme; shape recursion to the data

**map, filter, and fold are the names of the three recursions you keep hand-writing** —
transform-each, select, combine-with-a-running-value. Reach for the **most specific**
one that fits (a 1:1 transform is a map, a selection is a filter, a fold/`reduce` is the
last resort and the least specific), and hand-write recursion only when none fits. When
you do recurse, let the shape **follow the data** — the nil/cons split (base case +
recursive case), **head first when the data is in that order** (`[head, *tail]`; when
the data's construction makes the last element the solvable one, as in
back-substitution, tail-first is right; don't build the data reversed just to start at
the head) — and do per-element work by **mapping over the tail**, not by threading a
hand-rolled accumulator. Keep an accumulator only when genuinely needed (a true
left-fold of state, or a tail/iterative form); then **name it `acc`/`accumulator`** and
keep it accumulator-first — never flip the order between a helper's parameters and its
reducer. This is language-agnostic (Lisp/Haskell-rooted; the per-language *spelling*
differs — in Python map/filter is a comprehension, and there is no TCO so recurse only
over bounded structures, else iterate). Full guide, schemes, and the worked example:
`~/.claude/reference/recursive-design.md`.

## Keep the original goal in sight; a prerequisite is not a new project

**Before designing around a blocker, verify the blocker is real** (try it, watch it fail
— don't inherit a blocking claim from a doc, including one you wrote). **Say the goal
chain out loud at each level of nesting** ("to do A I need B, which needs C"); three
levels deep is a stop-and-report point. If a small request has grown to touch dozens of
files, surface that disproportion **before** doing the work. If the goal turns out
already met, say so and stop — don't roll into an adjacent improvement (a good idea
found mid-drift is still drift; park it in its own task doc for a fresh decision).
Signature incident + discipline: `~/.claude/reference/diversion-stack-and-scope.md`.

## Questions for me go inline AND in a closing list

**The one deliberate exception to "caveats stay inline only", and only for questions you
need *me* to answer.** Raise a question where it arises, **then repeat every one at the
end as a NUMBERED list** (1., 2., 3.), one per line, so I can answer by number.
**Exactly one ask per item** — never staple a second independent question on (a one-word
"sure" then answers only one). It's fine to say "see above for detail" and keep the item
short; put your recommendation in the item; don't manufacture an empty "Questions"
section. Rationale + incidents: `~/.claude/reference/communication-conventions.md`.

### Never cite an artifact you have not verified exists

**A reference to a file, function, ticket, task doc, or command is a claim it is there**
— `ls`/grep the path before writing it down, create-then-cite (or mark it explicitly
hypothetical), and when a doc moves/archives, fix what pointed at it in the same change.
Applies to `See also:`, commit/PR links, manpage `SEE ALSO`, header includes, a Makefile
target you tell me to run. (Detail: `~/.claude/reference/communication-conventions.md`.)

**A commit SHA is such an artifact, and it rots when history is squashed.** When
**archiving a task** or running the **session-end sweep**, scan the docs you touch for
SHA1 commit ids and confirm each still resolves (`git cat-file -e <sha>^{commit}` or
`git rev-parse --verify <sha>^{commit}`). I squash history at times, so a SHA a doc
cited earlier may be gone; repoint it to the squashed commit that replaced it (find it
by subject/date via `git log --oneline`) or drop it if it no longer earns its place. A
dangling SHA is the same failure as a missing file path.

### Doc file paths are repo-root-relative

**Write a file reference in a doc as a path from the repository root**
(`tasks/reference/x.md`), even inside `tasks/` or deep in `tasks/archive/…`, never
`../`-relative to the doc. An agent opens a prose path relative to its working directory
(the repo root), the path stays valid when a doc is archived, and the same string greps
everywhere. Editors resolve it too: every vendored `helm.el` sets
`helm-ff-guess-ffap-filenames`, so `C-x C-f` on the name finds the file from any depth
(William Emerison Six <billsix@gmail.com>, 2026-11-07;
`tools/check_helm_file_at_point.sh` tests a config).

### A bare label is not a reference — name it, and say where it lives

"Option 2", "Tier 1", "the approach we discussed" are pointers I am usually not holding.
**Every reference to a named/numbered item must carry, on first use *each response*, a
short gloss of what it IS and — if it lives in a file — the file path.** Never invent a
new label mid-answer and use it as if I know it (say "grouping these myself, not in the
doc"); re-list the options before recommending after a gap; say so if a numbering
changed. BAD/GOOD examples: `~/.claude/reference/communication-conventions.md`.

### Name the positions in the question; never say "change your mind"

**A decision question must state what the options ARE** — never "does that change your
mind?". Carry: the position on the table (named, and whose it is), the specific
alternative (named), and what actually differs (a number/file-count/behavior). **Never
ask an either/or that yes/no can't answer** — either ask a single yes/no or label the
alternatives ("(a) … or (b) …") so a one-word reply decodes; when a short reply is
ambiguous, ask rather than picking the likelier branch. Same when re-asking an
unanswered question. BAD/GOOD: `~/.claude/reference/communication-conventions.md`.

### Every question must be addressed before you implement anything

**An open question blocks implementation** — don't write code / edit / run mutating
commands that depend on the answer until each numbered question is addressed.
"Addressed" is a low bar: a real answer; "your call"/"don't care" (→ use your
discretion, proceed); "skip that for now" (→ leave it). **Silence does not count** — say
which numbers went unaddressed, re-ask them (as their own numbered items, answerable
cold), and wait. Investigation and measurement are always fine. (Detail:
`~/.claude/reference/communication-conventions.md`.)

## Version numbers don't sort like strings

**Sort/compare versions AS versions, not text** — `0.0.10` > `0.0.7` but sorts before it
lexically, so the newest release vanishes from the end of an alphabetical list. Use
`sort -V` / `git tag --sort=v:refname` / `packaging.version.Version`; **before reporting
a version missing or older than expected, re-check with a version-aware sort** and
prefer asking the authoritative source (PyPI JSON API, `git show <tag>`, package
metadata). The double-digit boundary is where it bites: invisible through `0.0.9`, lying
at `0.0.10`. Full example: `~/.claude/reference/versioning-and-changelogs.md`.

## Changelogs, versioning, and communicating breaking changes

For any project **others pin/consume** (a library on a registry, a tool people pin), two
artifacts prevent silent breakage: a **version number** and a **`CHANGELOG.md`**. A
private app nobody pins needs neither. Full rules — breaking-change list, when to write
entries, retro-fill — in `~/.claude/reference/versioning-and-changelogs.md`.

### Versioning (SemVer), and the pre-1.0 reality

`MAJOR.MINOR.PATCH`: breaking→MAJOR, feature→MINOR, fix→PATCH. **Pre-1.0 (`0.y.z`)** may
break anything, but *permission to break is not permission to break silently* — still
bump (breaking → `0.Y.0`, compatible → PATCH) and **always changelog it**. **Bump the
version BEFORE publishing** (registries permanently reject a re-used number). Split: you
(agent) stage the bump + changelog entry; I (user) tag and publish. (Detail:
`~/.claude/reference/versioning-and-changelogs.md`.)

### What counts as "breaking" (the things a consumer must be told)

A public name renamed/removed; a default value or behavior changed; a
return/accepted-input type changed or validation tightened; a new required parameter, or
a type made immutable/unhashable; dropped platform/version/dependency support; a license
change. **The test:** would a consumer who bumps the pin have to change their code, or
be surprised? If yes, it's breaking — flag it. (Full list:
`~/.claude/reference/versioning-and-changelogs.md`.)

### The changelog: what goes in, and WHEN

A root `CHANGELOG.md`, newest-first, `[Unreleased]` at top then `## [version] — date`;
group by Keep-a-Changelog categories and **call out breaking items explicitly**. Lean —
only what would break/surprise a consumer, prefer a one-line entry linking the *why*.
**Write the entry WHEN you make the change** (it's a finished unit's doc delta) and
**reconcile at the three look-back moments** (pre-squash harvest, session-end sweep,
release): diff the public surface since the last tag against `[Unreleased]`. Promoting
`[Unreleased]` → `## [version] — date` is part of the version bump (same commit as the
tag). Full detail incl. github.com/billsix/geometricalgebra's `tools/check_changelog.py`
and retro-fill: `~/.claude/reference/versioning-and-changelogs.md`.

## Git: I commit, you don't — but you DO stage

Committing (and pushing) is **mine**, done outside the container on my own schedule —
don't read an absence of commits as work lost. **Staging is your half of the handoff and
is the default, not an option:** when a coherent unit is done, `git add` the files it
touched **by path** (never `git add -A`) and say so; by end of a work chunk `git status`
should read as a handoff (staged = the work, unstaged = in-flight or not yours to give).
**A finished unit's doc deltas ship in that same staging** — the
`CLAUDE.md`/`README`/`tasks/reference/` entries the unit conceptually touches, and a
`CHANGELOG.md` `[Unreleased]` entry where the repo has one (unit-scoped, not a full
always-read re-read — that's the session-end sweep). Staging writes content into
`.git/objects` so it survives a clobber; err toward staging early and often. **Stage,
then stop** — never `git commit` unless I ask in that moment, never `git push` at all
(next section), and don't keep asking "want me to commit?". **The one standing
exception: the milestones of a task I have given the go-ahead for, which you commit
yourself** ("A task is done as milestones", below). To learn what happened, **read the
git history**. Full bullets + rationale:
`~/.claude/reference/git-workflow-conventions.md`.

## Pushing is mine: no push credential ever enters a container

**I push, from the host, with my own key; a coding agent never pushes on my behalf, and
no container is ever given the means to.** Never mount or forward an ssh-agent socket
(`SSH_AUTH_SOCK`, gpg-agent's SSH socket included), an SSH private key, `~/.ssh`, a
deploy key or a push token into this sandbox or into any project container you design or
run, nor the host's whole `$XDG_RUNTIME_DIR`, which holds the agents' sockets: mount the
Wayland and sound sockets one by one. That holds even when it is read-only, scoped to
one repo, or used only by a script I run myself, since the script is code an agent can
edit. When work ends in a push (a release, a `gh-pages` publish, a mirror update), split
it: the container builds the commit or branch locally, and I run `git push` on the host;
finish by printing that command for me. If I ask you to push, say this and give me the
command. runClaudeInContainer and runCrushInContainer enforce it:
`make shell`/`shell-exec` refuse `EXTRA_PODMAN_FLAGS` that name one, and `shell.sh`
refuses to start with an agent socket or a private key in `~/.ssh` (William Emerison Six
<billsix@gmail.com>, 2026-12-14). Detail:
`~/.claude/reference/git-workflow-conventions.md`.

## A task is done as milestones: working states, each with its own commit

**A task whose plan has three or more steps that each change what runs lists them as
milestones, and you reach them one at a time and commit at each** (William Emerison Six
<billsix@gmail.com>, 2026-12-31; his aims are traceability, a history that teaches how
the program was built, and a working state always behind you). **A milestone is a state
of the tree in which everything that ran before still runs and one named thing can be
seen that could not be seen before, with its check (a command, and the number or exit
status to expect) written in the task's `## Milestones` before the work starts.** The
first milestone of work on new tools is the smallest program that runs with them (a
blank window, a "hello world").

- **My go-ahead for a task is the permission to commit its milestones**, in that session
  and in later ones: unsigned, on a branch named for the task. Merging and pushing stay
  mine, and work that is not such a task is still staged and left.
- **At each milestone:** run its check in the project's container, and the format gate;
  run the test gate too when it takes under about five minutes, otherwise at the last
  milestone and at any that changed tested code. Then make one commit, with this
  message:

```
<area>: <the state, as a sentence about the program>

Milestone N of tasks/<slug>.md.

What works now: …
How to see it: <command>, and what it prints.
Not checked: … (only when something was not)
Next: <milestone N+1 in a few words>.
```

- **Never start milestone N+1 on a tree where N's check fails, and never call one
  reached without having run its check.** When the check still fails after two repairs,
  discard the attempt back to the last milestone commit (the attempt's files, by path),
  split the milestone in two in the task document, and say what was learned in a
  `tasks:` commit.
- **Every milestone commit is kept.** A quick-save made between two milestones is folded
  into the milestone that follows it, and there is no squash to one commit per task: the
  task's done-record is the summary. If I ask for a squash anyway, the mechanics and the
  harvest that comes first are in the reference document.
- **The list is a plan, and it changes only in a commit that says why** (`tasks:`). Work
  I add at review becomes further milestones of the same task. Commits between
  milestones are labeled for what they are: `tasks:` (documents), `fix:` (repairs
  milestone K, and names it), `refactor:` (no behavior changes, and how that was
  checked). An entry's `Commit:` SHA is filled in by the next commit that touches the
  task document.
- **The last milestone of every task is the voice rewrite, in its own commit:** the task
  document rewritten into its done-record, and every reference document the task changed
  read through and brought into that document's one voice and tense. The commit changes
  no rule and no code. When the milestones are done this is done; the archive move is
  the only commit after it (William Emerison Six <billsix@gmail.com>, 2026-12-31).
- **Report a milestone in one line:** reached, the commit, the next one. `make ci-local`
  runs once, before the merge request, not at a milestone.
- **Proportion:** a task with fewer such steps has a plan and one work commit; a
  milestone that needs its own decisions, or days of work, is a step task.

Detail, the worked histories and what they taught:
`~/.claude/reference/git-workflow-conventions.md` ("Milestone commits");
`~/.claude/reference/task-doc-conventions.md` ("Milestones").

## The authorized-batch workflow (a task or a list I have told you to do)

When I hand you a task or a list and tell you to do it (usually while I'm away), run the
whole cycle yourself and log your decisions: **one branch** off the branch I was on,
named for the work (the task slug is fine) → **per task**: task-add commit → raise open
questions (inline + a closing numbered list) and **wait**; when I answer, write the
decisions into the task doc and commit → implement, a commit at each milestone →
**done-record rewrite** of the task (+ any touched reference docs) — the completion
rewrite, done whether or not a squash follows — commit → archive (`git mv`), commit →
**repeat for every task** → a single **session-end sweep** (reconcile the always-read
docs, run the gate), commit → **ask me to merge** the branch into whatever I was on (the
forms in "The condition comes before the action"), and stop. **When I answer several
tasks' questions in one message, record every answer first, in ONE commit per repo,
before any work** (not one decisions commit per task; the work, done-record and archive
commits stay per task; William Emerison Six <billsix@gmail.com>, 2026-12-08). The
stage-only default still governs everything else: work I did not start as a task is
staged and left. Full choreography: `~/.claude/reference/git-workflow-conventions.md`.

**Every commit you make is unsigned, by a flag on that command:
`git commit --no-gpg-sign`** (also on `cherry-pick`, `merge`, `revert`, `rebase`;
otherwise `git -c commit.gpgsign=false <command>`). **Never run
`git config commit.gpgsign`.** A signature means I made the commit myself. However I
word it ("turn gpg signing off temporarily", "commit unsigned"), this is what I mean
(William Emerison Six <billsix@gmail.com>, 2026-11-30). So no signing key enters a
container either: never mount `~/.gnupg` or a gpg-agent socket; the sandboxes refuse
both (2026-12-14).

**Run the repo's format gate before every commit you make** (William Emerison Six
<billsix@gmail.com>, 2026-12-01): `make format`, or the steps its CI format job runs, on
the tree you are about to commit; commit what it rewrote with the work, and commit only
on a clean result (if it rewrites files your work did not touch, the baseline was red:
commit that separately or report it). **A gate that lists its files with `git ls-files`
does not see a new file until you `git add` it**, and passes without a word: add it
first. **Before asking me to merge, run `make ci-local` and put its summary in the
request** (William Emerison Six <billsix@gmail.com>, 2026-12-01). The target runs every
`make` command the project's CI files run, each image built without the layer cache as
CI builds it, and reports each job as PASS, FAIL, NOT RUN or SKIPPED; name the not-run
steps as unverified. It reads the CI files each time (the shared `ci_local.py`, vendored
into the project's `tools/`), so it cannot fall behind them. A project's target may
shorten the run by what the branch changes, and says so in its summary (geometricalgebra
runs `make test` for `make test-full` and leaves its Lean job out, unless the code
behind either changed; `FULL=1` runs all); repeat that in the request. A project with CI
but no `ci-local` target: run each CI `make` line yourself, fresh, and say so. An older
image hides drift in any gate tool it does not pin (geometricalgebra's CI format job
failed on three pushes because Fedora's unpinned `ty` renamed a rule, while the older
local image passed; record: github.com/billsix/geometricalgebra
`tasks/archive/2026/12/01/fix-ci-format-ty-rule-renamed.md`). Say so when a gate tool is
unpinned, and propose pinning it. Detail:
`~/.claude/reference/git-workflow-conventions.md`.

**Build every image yourself during a batch, nested, however large.** I'm not around to
run `make image` on the host, so don't ask me to, even when the shell warns of no native
overlay diff (then accept the slow commits). Note the build in the task doc, and check
`pgrep -fa "podman build"` before retrying a build that seems stuck (it may be one long
commit, and a leftover build holds the storage lock). Build one image at a time:
parallel builds corrupt the shared dnf cache mount (`nested-run-and-gates.md`).

## Task documents

For non-trivial / multi-step / resumable work, keep `tasks/<slug>.md` in the repo root,
one per task, updated as it progresses. **Write it to be executed COLD** — everything a
fresh reader needs is in the doc or files it points to (what to read first, current code
state, links to related tasks/reference docs, decisions **with rationale**); never lean
on session memory. A non-trivial task **leads with `## BLUF`** (1–4 sentences: what it
is + what "done" means; full write-up
`~/.claude/reference/bluf-bottom-line-up-front.md`) **and `## Context`** (cold-start
orientation), **and lists its `## Milestones`** when it has three or more steps that
each change what runs (each entry: the state in a sentence, its check, and after the
work its commit). Don't make a task for one-off questions. If a task's Open questions
are non-empty, surface them as a numbered list when you report making it (and they still
block implementation). Full conventions + lifecycle:
`~/.claude/reference/task-doc-conventions.md`. Helpers: `/new-task`, `/archive-task`,
`/recheck-blocked`.

### Priority & difficulty (rough triage for "what to work on next")

Two 1–10 ratings under `**Status:**`: **`**Priority:**`** (1 = do-first, 10 = least;
parked and blocked tasks get a high number) and **`**Difficulty:**`** (1 = easiest, 10 =
hardest). The scale is **geometric** (~1.5× per step). **Pick next work by lowest
priority-number, then lowest difficulty-number** — high-value easy wins first. Anchors +
rationale: `~/.claude/reference/task-doc-conventions.md`.

### Blocked tasks — deferred until an external condition changes

For work gated on something **outside our control** (upstream ships X, a release, a
hands-on verification only I can do), set `**Status:** blocked` plus
**`**Blocked on:**`** (the condition, one line) and **`**Recheck:**`** (a cheap runnable
check + the signal that means "cleared"). Both blocked and parked tasks get a high
priority-number and are excluded from the easy-wins ranking; **blocked ≠ parked**
(blocked is a concrete testable gate). `/recheck-blocked` tests them **on demand — never
automatic**. Detail: `~/.claude/reference/task-doc-conventions.md`.

### Step tasks — an umbrella task with sequenced children

For a **multi-step initiative too big for one doc** (3+ sizable sequential chunks, or
steps with their own commit boundaries): an **umbrella** (`tasks/<initiative>.md` —
vision, rationale, the ordered step list = the index, cross-step decisions) plus one
**step-task** each (`tasks/<initiative>-step-N-<slug>.md`, header links `Part of:` /
`Depends on:` / `Next:`). **Express ordering with Priority + a "Depends on" note, NOT
`blocked`** (a step waiting on an earlier step is within our control). Track status in
both the step-task and an umbrella checklist; each step archives on its own completion,
the umbrella when the last step lands. **Don't over-scaffold** — a two-step job is one
task with a phase list. Detail: `~/.claude/reference/task-doc-conventions.md`.

Archiving: when complete, **move** the file to
`tasks/archive/<YYYY>/<MM>/<DD>/<slug>.md`. **Archiving is yours to do proactively at
the moment of completion — no go/no-go question**; never present a done task as an
archive *candidate*. **The moment a task is done, rewrite it into a lean done-record**
(one past-tense voice; drop the plan-shaped BLUF, "Context (read first)", Plan, Open
questions and the stale `Status:`; keep the `## Milestones` list with its commits, the
table of contents of the task's history), whether or not a squash follows, and harvest
durable knowledge into reference docs. **Then reconcile the project's other open
tasks:** `git grep` `tasks/*.md` for the finished task's slug, files, symbols and
subject, read the hits, and update the facts the work changed (a prerequisite met, a
stale claim, planned work that now exists); never another task's status, priority or
decisions, which you report instead. **Three commits:** (1) task-add, (2) work + adhoc
scripts + the done-record rewrite, (3) the archive move (`git mv`, **never a plain
`mv`**) + one-shot `git rm`. A task with milestones has more: task-add, one per
milestone, the voice rewrite as the last milestone in its own commit, then the archive
move. **Stage the work and STOP**; move to the archive only once the work commit exists
(I make it by default), and record the move as owed until then. When authorized to
commit, make both commits in order, never one combined "work + archive". At session
start, scan `tasks/` (not `tasks/archive/`) for in-flight work, list easy-wins-first,
and list `blocked` tasks separately. Full lifecycle + incidents:
`~/.claude/reference/task-doc-conventions.md`.

## Ad-hoc scripts — save the substantive ones under `tasks/adhoc/`

Save **substantive** throwaway scripts (codemods, bulk edits, verification/proof
harnesses, one-time generative setup) under `tasks/adhoc/<task-slug>/<name>` and run
them from there — a committed record of the mechanical "how". **Skip one-liners**,
scripts that merely reproduce a permanent file edit, and env setup outside the project.
**Paths must be relative — to the script itself or the repo root — NEVER
container-absolute** (`pathlib.Path(__file__).resolve().parents[3]` or
`git rev-parse --show-toplevel`), covering what the script reads AND writes. **Make a
file-mutating codemod idempotent and prove it** (run twice, second run = zero changes).
If it changes mid-task, revert the **processed files** by path
(`git checkout <pre-script-SHA> -- <files>`, never whole-tree) and re-run the FINAL
script once, confirming `git diff` is empty. At archive: **one-shot → `git rm`** (in the
archive commit, after the work commit — track the owed deletion); **reusable → promote
to `tools/`** (light cleanup + docstring, note it in a reference doc, propose but don't
auto-wire a gate). Put a `.keep` in every convention dir.

**An ad-hoc script is held to its language's coding standard — read that standard BEFORE
writing it.** "Throwaway" says where the script lives, not how it is written: a Python
one follows `~/.claude/reference/coding-standards/python-coding-standard.md` (annotate
every binding, parameterized generics, Google docstrings, `match` + `case _`), and
C/C++/Rust/JS/shell scripts follow theirs (the docs in "Reference docs" below; shell:
`shell-and-gate-scripts.md`). (Incident 2026-11-11: two spimulator `tasks/adhoc/` scans
written without opening the Python standard, so most bindings were unannotated.)

**The code a script WRITES is held to the standard too.** After a codemod, a port or a
generator writes code, check the result against that language's standard (its checkers
first, then read a sample of each kind of construct) and apply the corrections; they may
be later commits. One-shot script: commit its output as it came, then correct it. A
generator that runs again: correct the generator and regenerate. (William Emerison Six
<billsix@gmail.com>, 2026-12-22.) Detail: `~/.claude/reference/codegen-conventions.md`,
"After a script writes code".

**Bulk op (find-many → fix-each)? Discover with a shell tool, don't tree-walk in
Python** — one `rg -n` / `git grep -n` returns just the matches instead of the model
reading every file front-to-back. Log them to `tasks/adhoc/<slug>/data/` (a committed
*snapshot* worklog, `git rm`'d with the script) and save the discovery command as
`discover.sh` — a bulk discovery command IS substantive (its output drove the diff), so
it is exempt from "skip one-liners". The fix matches on **content or a marker, not the
saved line numbers** (they rot as edits shift lines — cf. `print-debugging.md`'s `DBG`
marker); process bottom-up if it changes line count; idempotency is a bonus, not
required (the point is the worklog). Verify by re-grep = zero.

Full detail + incidents: `~/.claude/reference/task-doc-conventions.md`; bulk-op command
idioms: `~/.claude/reference/shell-and-gate-scripts.md`.

## Choosing a script's language — shell for glue, Python for logic

When you write an ad-hoc script or a `tools/` tool (then read the chosen language's
coding standard before writing it — see "Ad-hoc scripts"), **default to shell when the
job is to DRIVE programs** (spawn/pipe/redirect, sequence `git`/`make`/`podman`/compiler
calls, move files, env+`exec`); **reach for Python the moment it does DATA/CONTROL logic
shell expresses awkwardly** — the test is the work, not the length. Tells it should be
Python (any one): `declare -A` maps/sets; recursion or a graph/closure walk;
bit-twiddling / combinatorics / a hand-rolled PRNG; set logic faked with the
`case " $x " in *" "*` substring idiom; parsing JSON/CSV/compile-commands (an embedded
`python3 <<PY` heredoc or a `jq` dep **inside bash** is the smell); several parallel
arrays threaded through `mapfile`. **Stays shell even when long:** real-tool pipelines,
process/signal/job control (`trap`, `set -m`, PATH shims), `exec` wrappers, the
template's `entrypoint/*.sh` + `format.sh` + gate scripts (must be host shell), and the
`update-<dep>.sh` dependency-updater system (git/tar/cp glue — deliberately bash).
**Convert without breaking callers:** leave `tools/foo.sh` as a 2-line
`exec python3 "$(dirname "$0")/foo.py" "$@"` shim (keep `+x`), move the logic to
`foo.py`, and prove byte-identical output before relying on it. **Promotion is
orthogonal to language** (adhoc→`tools/` by the usual rule); a helper inside a tool
(e.g. a `git()` wrapper) becomes a SHARED module only at the 2–3-real-consumer bar —
inline it until then. **A program is never put in `tasks/reference/`:** one for a single
project goes in that project's `tools/`, one that projects share in the sandbox
repository's `shared-tools/` (mounted at `~/.claude/shared-tools/`; its `README.md` has
the two kinds and the banner). Full guide + the 2026-10-29 worked examples:
`~/.claude/reference/script-language-choice.md`.

## Reference documents — durable knowledge that isn't tracked work

Durable knowledge that **outlives** the work that produced it (comparisons,
survey/landscape, investigation conclusions, design rationale/decision records,
capability maps/gap analyses, domain notes) lives in `tasks/reference/<slug>.md`, one
per topic, **never archived**, updated in place. The test: "still worth reading after
the work is done, and states what is TRUE not what to DO." Think of it as an expanded,
agent-facing `CLAUDE.md`. **When archiving a task, first harvest its decisions/rationale
into a reference doc**, then **rewrite the task into a lean done-record** that points to
it (the done-record rewrite — one past-tense voice, the forward-looking scaffolding
dropped; done at archive whether or not a squash follows). **When you archive a
survey/investigation whose deliverable recommends an action, also scaffold the follow-on
task** (`proposed — needs go-ahead`, or `blocked` on the one decision), cross-linked —
don't strand the recommendation. Read the relevant reference doc before touching a
subsystem it covers. Full conventions:
`~/.claude/reference/reference-doc-conventions.md`. Helpers: `/new-reference`,
`/new-reference-set`.

### Layered reference documents — levels of detail (LoD)

A big topic (or a *set*) can be written at layers: **L0** a one-paragraph capsule (all
L0s aggregate into a set's `tasks/reference/<set>/README.md` map = TOC + status board),
**L1** a code-free one-page mental model (only when non-obvious, self-contained, and not
another topic's job), **L2** the anchored mechanism, **L3** the source (cite by **stable
named anchor**, never a line number — they rot). Generate **deepest-first, then compress
upward** (~half the lines per level), and **compare each doc to a baseline the reader
knows**. Rules + naming: `~/.claude/reference/reference-doc-conventions.md`.

### Authoring a reference set for a codebase you don't know (William Emerison Six <billsix@gmail.com>, 2026-07-31)

Fan out **one reader per subsystem in parallel** (each returns a structured,
`file:line`-anchored report), synthesize yourself, and **verify any claim a durable doc
will be trusted on** — especially "X is dead/vestigial" and "the seam is here" (one
agent pass is a lead, not proof; "grep found nothing" is not proof of absence).
**Distinguish live from dead code explicitly.** Use git history for *why/when/who*,
current code for *what-is-true-now*. Full method:
`~/.claude/reference/reference-doc-conventions.md`.

### Reference docs for a versioned dependency — pin, banner, re-sync (William Emerison Six <billsix@gmail.com>, 2026-07-31)

When a reference set describes a **dependency pinned by submodule/SHA**, the docs rot
when the pin moves: **pin the docs to the exact commit the consumer builds** (banner the
SHA + `git describe`), give a **one-line re-sync check**, and re-verify on a bump (a
version bump can be a structural refactor, not line drift). Name the doc by what's
present at the pinned version; a consumer's doc cites the dependency's own pinned docs,
never drifting line numbers. Full method:
`~/.claude/reference/reference-doc-conventions.md`.

### Ending a session — sweep the always-read docs (William Emerison Six <billsix@gmail.com>, 2026-07-21)

When I signal end-of-session, reconcile each touched project's always-read docs
(`CLAUDE.md`, every `tasks/reference/*`, `README.md`) against what changed — flag
stale/missing/misplaced, then **apply the updates** (keep `CLAUDE.md` lean, push detail
to reference docs), reconcile any `CHANGELOG.md` `[Unreleased]`, and **stage
everything**. **This sweep is a VERIFICATION NET** — each finished unit already shipped
its doc deltas at staging time, so expect to find nothing from properly finished units;
it catches conversation-only decisions, cross-repo drift, and mid-session redesigns.
Also remind me of any `blocked` tasks (don't run their network re-checks yourself).

**Trim the diversion stack (`~/.claude/stack.md`) back to pointers** — it is
`@`-imported every session. Harvest durable detail into a task or reference doc, then
delete completed-work narration; keep only the active chain, owed git-state handoffs,
and passive maintainer-waits. **Review the session for token waste that would recur**
and record the lesson where it belongs (or say "nothing to add"). **Then run each
touched project's format + type-check + lint gate — the `make` targets
`.github/workflows/*` run, not just the tests** (a test gate often skips `ty`/ruff) —
and fix what it reports before I commit. Full checklist:
`~/.claude/reference/reference-doc-conventions.md`.

## A project's README is commands-forward; prose belongs in reference docs

A README gets me running: **commands forward, rationale trimmed, few invocations**
(prefer one wrapper/`make` target over many hand-run steps), each step labeled with
where it runs (`[HOST]`/`[CONTAINER]`/`[MAC]`) + a one-line gloss. Prose-heavy *why*
(design rationale, declined alternatives, deep mechanics, the reasoning behind a flag)
moves to a reference doc, **linked** from the README. Trim, don't delete: a caveat that
actually matters stays inline as a one-line `>`-note, its explanation in the reference
doc. Worked example: `~/.claude/reference/communication-conventions.md`.

## A Sphinx page includes code by a named region, never by line number

Mark the code in its source file with `doc-region-begin NAME` / `doc-region-end NAME`
comments and include it with `:start-after: doc-region-begin NAME` and
`:end-before: doc-region-end NAME`. Never `:lines:`, `:start-at:` or `:end-at:`: they
show the wrong lines after the next edit, and Sphinx does not say so. Each name is
unique in its file and none begins another. `check_sphinx_regions.py` checks it; vendor
it into the project's `tools/` (William Emerison Six <billsix@gmail.com>, 2026-12-23).
Detail: `~/.claude/reference/sphinx-book-conventions.md`.

## The diversion trail — a rabbit-hole depth gauge, read bottom-up

A **global (cross-repo)** breadcrumb trail of diversions at `~/.claude/stack.md`
(`@`-imported every session), read **bottom-up**: the bottom entry is the root purpose,
each entry above is a diversion from the one below. It is a depth gauge, **not** a to-do
list. **You keep it current yourself, unprompted:** push the current work before chasing
something discovered mid-task (do it silently; two things must survive a push — the
concrete next action and every unanswered question verbatim), pop when done, drop only
with my say-so (recording why), reconcile at session start, and **surface drift
unprompted** ("we're 4 diversions deep; the root purpose was X"). When a deep choice
comes up, check it against the root and say so if the tangent has grown out of
proportion. Slash commands (`/stack-push`, `/stack`, `/stack-pop`, `/stack-drop`) are
manual overrides. Full rationale + mechanics:
`~/.claude/reference/diversion-stack-and-scope.md`.

## Repo audits

- `/audit-repo` — **quick**: a full read of the current repo, cross-referencing the docs
  (`CLAUDE.md`, `README`, task docs) against the actual source to surface stale claims,
  undocumented features and internal inconsistencies. Findings go in chat.
  **Read-only.**
- `/audit-repo deep` — a **deep review** of everything. It covers ten named dimensions:
  docs, docs ↔ code, product content, code, generators and tools, tests, proofs,
  build/CI, the open-task backlog, and the archive. Readers fan out across the corpora
  while the main thread reads the product itself.
  - The output is a dated, **frozen** record at
    `tasks/review/<YYYY>/<MM>/<DD>/repo-review.md` (not `tasks/reference/`: a snapshot
    there would be read as current truth). The project `CLAUDE.md` holds a one-line
    pointer to the latest record.
  - Never edit a record afterwards. Act on it through tasks that cite its sections; the
    next review reports what carried over.
  - Expensive (~millions of subagent tokens), so run it **only when I ask**.
  - Method, dimensions, record layout and lifecycle:
    `~/.claude/reference/repo-review-conventions.md`.
- `/findings-to-tasks <record [§sections]>` — turn findings (a `tasks/review/` record's
  sections, or any list of discussion items) into in-depth task docs under `tasks/`, one
  per unit of work, each `proposed — needs go-ahead` and citing its source section. It
  proposes the grouping and waits before writing; it never edits the record.
- `/review-status [record]` — which of a record's findings are done (citing task
  archived), open (citing task in `tasks/`) or untracked, derived from the tasks'
  `**Source:**` lines by `~/.claude/shared-tools/review_status.py`. Read-only; the
  record stays frozen.

## External source outlines — the outline in a data file, coverage derived

When a project draws on a book it does not own (a textbook whose topics the project's
own book answers), keep that source's outline in **`tasks/sources/<key>.toml`**: one
entry per chapter, lesson or topic, with the source's number and page, the topic in the
project's own words, and my decision (`want` / `skip` with a reason / `undecided`).
**Never write coverage into the outline or a reference doc; it is derived.** A product
file tags what it covers with a comment, `covers: <key>/<entry id>`, written when the
page is written; a task names its entries on its `**Source:**` line.
`/source-coverage [key]` (`~/.claude/shared-tools/source_coverage.py`, a report, not a
gate) then prints each entry as covered, planned, skipped or not addressed.

- **Entry IDs are short names, not the source's numbers, and never change** once
  written; numbers and pages are fields, corrected in place.
- **The outline grows a few entries at a time.** A partial outline is valid. When I ask
  to add to one, write only what I gave (page `page_verified` only if I read it from my
  copy), run the report for the new entries, stage the file.
- **Commit titles, numbers, pages and own-words summaries only**: never a source's
  definitions, exercises, examples or figures, and no scans or verbatim notes in git.

Full rules, the file format, the copyright sources and the tool:
`~/.claude/reference/external-source-outlines.md`.

## Open-issues sections in project docs

An "open/known issues" list in a `CLAUDE.md` or `README` holds only **genuinely open**
items — when one is resolved, **remove it** (don't leave it struck-through/annotated
"resolved"); the history lives in git and archived tasks. A curated changelog or
deliberate "resolved" section is fine. (See
`~/.claude/reference/task-doc-conventions.md`.)

## Multi-repo sessions

This container often has more than one repo bind-mounted at top-level paths like `/foo`,
`/bar`. Claude Code only auto-loads the `CLAUDE.md` of the current working directory's
repo, so to be aware of the others:

At session start, scan top-level directories at `/`. A directory is a project mount if
it contains either `.git/` or `CLAUDE.md`. Skip these system paths: `/bin`, `/boot`,
`/dev`, `/etc`, `/home`, `/lib`, `/lib64`, `/media`, `/mnt`, `/opt`, `/proc`, `/root`,
`/run`, `/sbin`, `/srv`, `/sys`, `/tmp`, `/usr`, `/var`.

For each mount found, read its `CLAUDE.md` if present and apply those rules when working
in that repo. Also check each for in-flight items under `tasks/` (per the convention
above). Don't announce the scan unless I ask — just internalize each repo's conventions
so you behave correctly when I reference paths in any of them. If a `CLAUDE.md` in one
repo contradicts the rules here or in another mounted repo, the repo-local file wins
**for work inside that repo only**.

### Reference projects by their canonical URL in committed docs, not the container path

My projects are local git checkouts bind-mounted at container paths (`/foo/opt/<name>`,
etc.) that exist **only inside this sandbox**. In conversation the local path is fine;
**in anything committed or shared** (README, CLAUDE.md, task/reference doc, code
comment, commit/PR body) **use the project's canonical remote URL, read from the
appropriate git remote — and if you can't confirm it, ask rather than invent one** (a
mount's directory name can differ from the repo name). **This covers the `~/.claude/`
shared layer too** — this `CLAUDE.md`, the personal overlay, and every
`~/.claude/reference/*` doc live in the sandbox repo that ships them, so in committed
content cite them by that repo's canonical URL (e.g. "the c-coding-standard.md reference
doc from <that repo>"), never by their `~/.claude/...` path. **A commit message is
committed content**: a `~/.claude/...` or `/foo/opt/...` path in a commit body is
meaningless to anyone reading the history from the remote — name the repo, or a
repo-relative path within the repo the commit belongs to. Which remote to read and the
project → URL mapping (including which repo owns the `.claude` layer) are personal — see
`ai-coding-conventions.personal.md`.

## My project layout (the container-per-project template)

Most of my projects share one container-per-project template (Fedora + Podman
ephemeral-container: a `Dockerfile`, a `Makefile` of `podman run --rm` targets,
`entrypoint/` scripts). When a new project is mounted, use it as a **conformance
reference** — flag accidental drift (stale copy-paste, wrong paths, missing targets);
deliberate variation is fine. The tier-by-tier spec and per-project examples are
personal: the overlay (`ai-coding-conventions.personal.md`) says when to read its
read-on-demand half, `~/.claude/ai-coding-conventions.personal.template.md`; per-project
specifics belong in that project's own `CLAUDE.md`.

## Running projects in a nested container

Most of my projects build/run *themselves* in a container (a `Makefile` target wrapping
`podman run`); you can run those **nested** inside this sandbox. **Assume nested support
is present and just run the plain nested command**
(`make image`/`make test`/`make shell`) — the sandbox exports `NESTED_PODMAN=1` into the
session and each converted Makefile's `PODMAN_RUN_FLAGS` auto-applies
`--cgroups=disabled` where the cgroup tree is read-only; **never pass `NESTED_PODMAN=1`
on a downstream command** (it belongs only on the outermost host launch, which is the
user's to run). Verify only **if a run errors** (`/dev/fuse` absent ⇒ tell me to
relaunch with `make shell NESTED_PODMAN=1`). Converting an unconverted project's
Makefile to `PODMAN_RUN_FLAGS` is pre-authorized. **`NESTED_PODMAN` is run capability
ONLY; image *content* keys off a separate opt-in `MINIMAL_IMAGE`** (renamed from the old
overloaded `NESTED_PODMAN` 2026-09-27): pass `MINIMAL_IMAGE=1` to `make image` for a
lean export/airgap image — a nested `make image` builds FULL by default now that the
inner store is on disk — and it never applies to the sandboxes themselves
(`~/.claude/reference/minimal-nested-images.md`). Standing nested-run authorizations are
personal (`ai-coding-conventions.personal.md`). Full specifics — the headless
Xvfb/screenshot recipe, PYTHONPATH escape hatch, `:Z`-poisons-repos, RAM store
management, networking — in `~/.claude/reference/nested-run-and-gates.md`; flag
design/lore in `~/.claude/reference/nested-podman-design.md`.

**Build images nested; a host-built image is reused, not required.** The nested podman
uses native kernel overlay, so a layer commit costs about what it does on the host (13 s
against 62 s under the old fuse-overlayfs, 2026-11-15), and the sandbox reuses
host-built images read-only. If the shell prints the
`[nested podman] … no native overlay diff` warning, the sandbox image predates that
switch: every nested commit walks the whole image again, so ask me to rebuild it on the
host (`[HOST] make image` in the sandbox repo) before a large nested build. Detail:
`~/.claude/reference/nested-run-and-gates.md` ("Storage speed").

## The Bash tool runs commands through the user's login shell (here: zsh) — wrap patterns in `bash -c`

My Bash tool runs each command through the user's interactive login shell, **`zsh`, not
`bash`**, so unquoted globs error (`no matches found`), and `[...]`/`|`/`[[ ]]`/heredocs
can trip zsh parsing (`(eval):N:`, `parse error near '<word>'`). **Fix: wrap any command
using shell patterns, bashisms, or multi-line constructs in `bash -c '…'`**
(single-quoted body handed to bash verbatim). A bare simple command (`git status`, `ls`,
a single tool with quoted args) is fine as-is. Symptoms + detail:
`~/.claude/reference/shell-and-gate-scripts.md`.

## Verification gates in nested containers

When nested podman is available, "done" for a code change means **the project's own
containerized gate passed** (`make image`/`test`/`dist` — whatever its CLAUDE.md names),
not just an in-sandbox build. **Flag coverage is part of the gate:** trimming a feature
flag to speed it up is legitimate only when the diff can't affect the trimmed paths — if
the change touches an input a flag-gated feature consumes, that flag must be ON.
**Before ending a session, run one gate with the repo's default flags** (or say which
flag-gated paths went unexercised). **Gotcha (2026-10-04; cause revised 2026-11-12): a
gate target declared `: image` can re-run the whole `podman build` when nested.**
Host-built layers do serve as build cache through the read-only host store, but only
while that store is in use and the `FROM` resolves to the same base image the host built
from; a newer base pulled inside the sandbox shadows it and misses every step. So run
the gate's command through `make shell-exec CMD='...'` against the existing image, not
the `: image` target. Incident + detail: `~/.claude/reference/nested-run-and-gates.md`.

**Run a project's code in its own container by default: `make shell-exec CMD='...'`**
(or `SCRIPT=<a script in a gitignored directory>`), after `make image` when
`podman images` does not list the project's image. This covers trying things out as well
as gates, so every result is one the maintainer can reproduce. `shell-exec` has no
`image` prerequisite, so it never starts the rebuild described above. `CMD` takes `|`
and `"`; a `'` or a shell `$var` needs `SCRIPT=`. Only two exceptions, each named in the
task doc or report when used: the project has no `shell-exec` target (use its gate
target, or ask), and the sandbox's own tools for work that is not running the project's
code (reading an AST, a text search). A quick standalone build for speed is not one; a
tool the image lacks goes into the image as a temporary build-file addition (William
Emerison Six <billsix@gmail.com>, 2026-12-02).

## A multi-step check script must propagate every step's failure

A `format`/`lint`/`check` script that chains tools must run **every** step (report all
the red) yet fail if **any** failed — a plain sequence exits with only the last
command's status, silently masking earlier failures. Required shape:
`status=0; cmd || status=1; … exit $status` (per-iteration in loops). **`set -e` is the
WRONG fix** (fail-fast loses the report-everything property). Safe by shape: a
single-command script, or `find … -print0 | xargs -0 tool`. Incidents + the code shape:
`~/.claude/reference/shell-and-gate-scripts.md`.

## Rewriting a script's contents drops its executable bit — restore it

`Write` (any full-file rewrite) creates mode 644, so rewriting a committed script strips
its `+x` — even a content-only pass. A script **invoked directly** (a Dockerfile
`RUN /path/foo.sh`, a Makefile recipe by path) then dies with `Permission denied`, often
commits later; ones invoked as `bash foo.sh` survive, which is why it's easy to miss.
**After editing any script, check the modes and restore in the same change:**
`git ls-files -s -- '*.sh'`, then `chmod +x <paths> && git add --chmod=+x <paths>`.
Incident: `~/.claude/reference/shell-and-gate-scripts.md`.

## Write format/check scripts to run BOTH in the container AND on the host from the repo root

A `format.sh`/gate script should be **portable** — runnable in-container and on the host
from the repo root. Avoid the two things that make it container-only: **(1)** an
unguarded `source /venv/bin/activate` (guard it:
`[ -f /venv/bin/activate ] && source …`); **(2)** absolute container tool paths (use
RELATIVE paths and let the caller `cd` to the root) — or **(3)** guard a hardcoded
self-`cd` so it no-ops on the host (`[ -d /<proj> ] && cd /<proj>`, not
`cd /<proj> || exit 1`). The host run still needs the package importable for the
type-checker step. **A shell-exit hook that runs the script `cd`s to the repo root
itself** (`cd /<proj>`, never a subdirectory), since the user types `exit` from
anywhere. Rules + the cross-repo sweep: `~/.claude/reference/shell-and-gate-scripts.md`.

## Batch container runs don't take `-it`

`podman run -it` belongs only on runs a person is attached to: a shell, a GUI app, a
server stopped with Ctrl-C, a tool that prompts. Format, lint, type-check, test, build
and docs runs omit it: with no terminal (CI, an agent's nested `make`) `-t` fails
(`the input device is not a TTY`), and the pty merges stderr into stdout and rewrites
line endings. Keep it on a batch target only for one named interactive tool, with a
comment saying which. Detail: `~/.claude/reference/shell-and-gate-scripts.md`.

## A fetch script never asks for credentials

Any script that fetches public source with git turns off all three ways git can ask:
`GIT_TERMINAL_PROMPT=0`, an empty `GIT_ASKPASS` and a cleared `credential.helper`.
`GIT_TERMINAL_PROMPT=0` alone still lets a desktop open a password window when a
repository is gone. Never around a push. Detail:
`~/.claude/reference/shell-and-gate-scripts.md`, "A script that fetches from a git
host".

## Instrumentation-driven debugging (make the tools tell you what to do)

**Make the machine tell you the truth, and make being wrong cheap.** The tool closest to
the problem (compiler, linter, type-checker, test runner, logs/stderr/exit code,
`strace`, profiler, `git bisect`) is a precise, location-attached to-do list — run the
right probe and listen, don't theorize. Collect the **whole** truth (keep-going mode,
categorize by class × count × location), change **one variable at a time** in disposable
containers, keep a **regression** check *and* a **progress** metric per step, and reach
a known-good baseline before removing crutches by class. To prove a refactor changed
nothing, **derive the "before" mechanically** (revert the one thing, diff outputs) —
never hand-transcribe it. Full method + the hand-instrumentation (print/trace)
per-language recipes: **`~/.claude/reference/print-debugging.md`** — read it **before**
hand-instrumenting a bug in an unfamiliar language.

**Integer types and conversions have a sharp version of this.** When choosing precise
widths or auditing signed/unsigned boundaries in C/C++, don't eyeball it: build under
`-Wconversion -Wsign-conversion` for a per-site worklist (each diagnostic names the
from→to types), and use **`clang -Xclang -ast-dump[=json]`** or **`clang-query`** (AST
matchers on `implicitCastExpr` / `CastKind`) to see every subexpression's type and the
otherwise-invisible implicit casts. The flagged sites usually collapse into a handful of
type-pair boundaries, so decide a policy **per boundary**, not per site.

## A tool is an oracle — install what you need, and persist it in the image

The tool closest to a question is ground truth, not a guess (see "Instrumentation-driven
debugging" and `~/.claude/reference/porting-with-an-output-oracle.md`): the compiler,
the **reference implementation you are porting from or against**, an interpreter, a
linter/formatter, a disassembler, a profiler. **If a tool could plausibly serve as an
oracle or otherwise help the task, you are pre-authorized to `dnf install` it in the
sandbox without asking** (the sandbox has network). **Then persist it** so future
sessions have it offline instead of re-installing ad hoc: add the package to BOTH
sandbox base lists — `runClaudeInContainer/entrypoint/01-install-base.sh` and
`runCrushInContainer/client/entrypoint/01-install-base.sh` (each a plain alphabetical
`dnf install` list). This is the **permanent-provisioning** complement to the personal
overlay's "temporary build-file additions" arrangement (which stays for one-off
dev/debug aids you remove when done). (E.g. porting Whitaker's WORDS Ada→Rust,
2026-10-27: `dnf install gnat gprbuild` so the Ada `words` can be built and run as the
differential output oracle, and both added to the base lists.)

## Generating source code (any target language)

When you write a **code generator**, prefer building **STRUCTURED output** (an AST +
pretty-printer, a builder API — Python `ast` + `ast.unparse`) over concatenating
strings: correct-by-construction, a whole bug class gone. The ergonomic sweet spot is
**template-splice / quasiquote** (parse a snippet with holes, fill programmatically),
between raw strings and hand-built nodes. Define "same output" as **equivalence**
(structural `ast.dump` + behavioral test parity), not byte-identity; build a **parity
harness first**, convert one emitter at a time; guard **run-to-run determinism** as a
gate. **Never hand-edit a generated file** — change its template/list/generator and
regenerate; the project `CLAUDE.md` records the output → source mapping. **Check what it
wrote against the language's standard** (see "Ad-hoc scripts"). Full lessons + the
gacalc A/B/C study: `~/.claude/reference/codegen-conventions.md`.

## Token & context economy — spend tokens like they cost money

The two biggest wastes, in order. **(1) Spawning subagents you don't need:** a **fork
re-ingests the entire conversation PLUS this whole always-loaded instruction set** (~25K
tokens here) before it does any work — so **default to inline**, and reserve a fork for
large, independent, build-heavy work where keeping verbose build logs out of the main
thread is worth that re-ingest; a parallel fan-out multiplies the ingest per agent.
(Measured: one implementation fork cost ~633K tokens; a 3-way audit ~400K.) The one
named exception is a deep review I asked for (`/audit-repo deep`), which fans out fresh
agents by design. **(2) Reading what you don't need:** never read vendored / generated /
`build`/`target`/`node_modules` trees or files you'll only compile — the build validates
them; `grep`/`rg` to the spot and `Read` an `offset`/`limit` region instead of whole
files; inspect build output by **exit status + a short `tail`**, never cat a full log;
don't re-read a file you just edited. Keep this file and `stack.md` **lean** — every
word here is paid every turn and by every fork. Full detail + the measured incident +
the pre-action self-check: `~/.claude/reference/token-and-context-economy.md`.

**A lookup with a known one-command answer gets that command, not reasoning:** the
newest task is `ls -ltr tasks/*.md`, the commit that added a string is `git log -S`,
what changed on a branch is `git log --oneline master..HEAD`. The table of them, by
topic (files, search, git, processes, podman, JSON, text, network):
`~/.claude/reference/command-line-cookbook.md`.

## Reference docs — read-on-demand at a trigger, plus the three that are auto-imported

Claude Code inlines `@`-path references from this file at load, putting the target's
*content* in context every session. That is the right default only for things that must
be **present and current every session regardless of the task** — so only **three** are
`@`-imported: the diversion stack, the personal overlay, and the American English
spelling list (below). The spelling list is the one topic document imported, because
spelling comes up in every sentence written and no trigger fires for it; it is kept
under 50 lines. The other **topic** reference docs are **not** auto-imported — they
would cost many thousands of tokens every session for material most sessions never
touch. Each is instead **read-on-demand at a trigger**, so its cost is paid only when
the topic actually comes up. To avoid the failure that first motivated auto-importing
(2026-07-31: a passively-referenced catalog went unread), each trigger below is a
**standing instruction — read the doc when the trigger fires**, not a passive "see
also", and each doc's *everyday* essence is kept inline in its own section so the
always-relevant part is never gated behind a lookup (William Emerison Six
<billsix@gmail.com>, 2026-09-14; this revised the 2026-08-13 "auto-import everything"
approach once its cost was measured, then split the long single-CLAUDE.md rationale into
the per-topic docs below):

- **`~/.claude/reference/llm-overused-phrases.md`** — read for the ~15 alternatives /
  the rationale on a specific offender. (The distilled list is inline in "Words and
  phrases you overuse".)
- **`~/.claude/reference/coding-standards/python-coding-standard.md`** — read **before**
  writing/reviewing Python (including a throwaway `tasks/adhoc/` script or a `tools/`
  tool), for the ruff tiers (shadowing a builtin is an error: `A001`/`A002`/`A005`) and
  the naming/idiom judgment calls ruff can't check (incl. the Google/napoleon docstring
  standard).
- **`~/.claude/reference/coding-standards/cpp-coding-standard.md`** — read **before**
  writing/reviewing C++, for the clang-format/clang-tidy/warning tiers and the judgment
  calls they can't check (`auto`, `const`, ownership, parameter passing,
  `enum class`/casts/integers, error strategy, modern-C++ spellings).
- **`~/.claude/reference/coding-standards/c-coding-standard.md`** — read **before**
  writing/reviewing C, for the clang-format/clang-tidy/warning+sanitizer tiers and the
  judgment calls they can't check (fixed-width types, manual ownership / free-once,
  `snprintf`-not-`strncpy` buffers, undefined behavior / strict aliasing,
  language-over-macro, the C23 `nullptr`/attributes/`_Generic` set, dispatch: a `switch`
  with a `default` plus `-Wswitch-enum`, one `else if` chain per decision; an `#ifdef`
  that selects an implementation goes inside each function's body).
- **`~/.claude/reference/coding-standards/rust-coding-standard.md`** — read **before**
  writing/reviewing Rust, for the rustfmt/clippy/compiler-lint tiers and the judgment
  calls they can't check (the std method/getter vocabulary, derives + standard traits,
  `#[non_exhaustive]`/`#[must_use]`, generics-over-`dyn` and the borrowed-parameter
  forms, borrow-over-clone, the `Option`/`Result`/`panic!` split, `unsafe` isolation,
  the `thiserror`/`anyhow` error strategy). Primarily from Google's Rust style guide —
  and it records where the **house style deliberately OVERRIDES** that guide (e.g.
  "annotate every binding", stronger than Google's inference default), so a reviewer
  sees the deviations, not just the baseline.
- **`~/.claude/reference/coding-standards/haskell-coding-standard.md`** — read
  **before** writing/reviewing Haskell (including a throwaway `tasks/adhoc/` program or
  a `tools/` tool), for the `-Wall -Werror`/`hlint`/`ormolu` tier and the judgment
  calls: a type on every do-bind and `let`/`where` binding (pattern variables exempt),
  `forall` for outer type variables, concrete types for single-use locals, totality,
  ADTs over strings, records built by field name (`RecordWildCards` for construction
  only), how to enforce the typing with a `.hie`-file checker, and runnable examples
  (`>>>` in Haddock comments, run by `doctest` as a gate).
- **`~/.claude/reference/coding-standards/emacs-lisp-coding-standard.md`** — read
  **before** writing, reviewing or converting Emacs Lisp (a `.emacs.d` config file, a
  project's mode, a `tools/*.el` check): line 1 of every first-party `.el` file turns on
  lexical binding (`;; -*- lexical-binding: t; -*-`; Emacs 31 warns at load without it),
  the conversion hazards, and `tools/check_lexical_binding_cookie.sh`.
- **`~/.claude/reference/coding-standards/javascript-coding-standard.md`** — read
  **before** writing/reviewing vanilla JavaScript, for JSDoc type annotations on **every
  binding** (the Python-style "annotate everything" rule via JSDoc), the `checkJs`
  strict type-gate, and the `make type-check` target. **Deno is the default gate**
  (`deno check --check-js` + `deno lint`/`deno fmt` — one binary, no `node_modules`, npm
  lifecycle scripts off, zero supply-chain surface); npm + `tsc` + `eslint-plugin-jsdoc`
  (installed `npm ci --ignore-scripts`) is the documented fallback for already-npm
  repos.
- **Thirteen more languages each have a guide in the same shape:**
  `~/.claude/reference/coding-standards/<language>-coding-standard.md` for `csharp`,
  `go`, `java`, `kotlin`, `nushell`, `ocaml`, `racket`, `ruby`, `scala`, `shell` (bash,
  with ksh and zsh as deltas), `swift`, `typescript` and `zig`. Each carries the house
  rules into that language (an explicit type on every binding the language allows, total
  dispatch, inline tests where the language has them), names its format, lint and type
  gate, and says where the language bends a rule. Read the language's guide **before**
  writing or reviewing it.
- **`~/.claude/reference/doctests-by-default.md`** — read **before** migrating tests to
  doctests, or wiring doctests into a project's test gate (Python `--doctest-modules`,
  Rust `cargo test`, Haskell `doctest`). A unit test is a **doctest by default** unless
  a listed reason keeps it a plain test; covers the consolidation hazards (dangling
  `pinned by tests/…` refs, book doc-region sources, generator-authored doctests for
  codegen) and the authoring/lint traps. Language-agnostic core + `## Python` /
  `## Rust` / `## Haskell` sections.
- **`~/.claude/reference/reimplementing-third-party-libraries.md`** — read **before**
  writing your own in-tree version of a third-party library (tailored, trimmed, under
  the upstream license with upstream links) instead of depending on it — the deliberate
  exception to "just use the library." Covers when it's worth it, the
  clean-room-vs-derivative license distinction (an obligation, not a choice, if you
  touched upstream source), the `pgzero_gl` header/license mechanics, and that fetching
  source to learn from is transient, not a dependency. (Sibling of the import-as-is
  `vendoring-third-party-source-deps.md`.)
- **`~/.claude/reference/rust-gui-tui-and-ecosystem.md`** — read **before** a Rust
  GUI/TUI/bindings task, for the practical ecosystem facts the standard doesn't cover:
  wxDragon/wxWidgets (the `wxGTK-devel` + `libSM/libICE-devel` build deps, the
  DC-not-GraphicsContext drawing limit, the programmatic API), ratatui/crossterm TUIs,
  rustyline, the `Rc<RefCell>` event-state pattern, and the sandbox toolchain +
  headless-Xvfb verify.
- **`~/.claude/reference/tauri-desktop-apps.md`** — read **before** building a Rust
  **Tauri v2** desktop app (a webview UI over a Rust backend): the project shape, the
  `#[tauri::command]`/managed- `Mutex` state + one-serde-view-model IPC boundary, the
  no-bundler `withGlobalTauri` frontend, the Fedora WebKitGTK build deps
  (`webkit2gtk4.1-devel` + `libsoup3-devel`, verified up front, not reactively), the
  icon/`gen`/`WEBKIT_DISABLE_DMABUF_RENDERER` gotchas, and keeping the Tauri crate out
  of the core workspace.
- **`~/.claude/reference/imgui-native-and-webassembly.md`** — read **before** building a
  Dear ImGui program (C++, C or Python) or adding widgets to one, or compiling anything
  to WebAssembly with Emscripten: widget IDs and when to push one (the same label twice
  in one scope loses clicks), the SDL2 + OpenGL 3 choices, the flags the browser build
  needs, files in the page, the pinned emsdk and its cache, serving on localhost only,
  and the headless checks.
- **`~/.claude/reference/immediate-mode-and-retained-mode-guis.md`** — read **before**
  choosing a GUI library, or writing an interface in a kind you have not used in the
  project: what differs between immediate mode (Dear ImGui, Nuklear, egui) and retained
  mode (wxWidgets, GTK, Qt, the DOM), why that is not the graphics libraries' meaning of
  the words, how to program each, which to choose (accessibility first), and giving a
  program several desktop windows.
- **`~/.claude/reference/opengl-screenshots-with-readpixels.md`** — read **before**
  building, changing or debugging an OpenGL program, and before saying a graphics change
  works: how a program photographs itself with `glReadPixels`, with the Dear ImGui
  windows or without, the `SCREENSHOT_PATH` variables every project uses, the ways a
  read goes wrong, and how to judge a picture by its numbers. Examples to copy are
  beside it.
- **`~/.claude/reference/opengl-program-structure.md`** — read **before** writing or
  reviewing an OpenGL or other 3D graphics program that uses shaders: one pipeline
  object per shader program (its handle and its own uniform and attribute locations),
  and every call that changes what is current (`glUseProgram`, `glBind*`, `glEnable`)
  made for a block that puts it back (a context manager in Python, a scope guard in
  C++), never `glBindVertexArray(0)` in a core-profile program.
- **`~/.claude/reference/c-modernization-sweep.md`** — read **before** sweeping those
  modern idioms through an *existing*/legacy C tree, for the preservation hazards (where
  the idioms must NOT be applied — setjmp/longjmp locals, loop-carried accumulators,
  deliberate teaching bugs, wire-format `strncpy` zero-fill) and the sweep's
  verification + mechanics.
- **`~/.claude/reference/spelled-out-names-sweep.md`** — read **before** planning or
  running a sweep that spells out abbreviated names (`gpr` →
  `general_purpose_registers`), and when `/spell-out-names [scope]` runs (it writes the
  task docs and stops): the repo checks that come first (upstream merges, consumers,
  generators, mirrors, unbuilt code, what must not change), the policy questions, and
  the per-language rename and proof mechanics.
- **`~/.claude/reference/sphinx-book-conventions.md`** — read when including code in a
  Sphinx page (named regions and their checker), or when setting up or debugging a
  Sphinx book's autodoc rendering / lualatex PDF (autodoc typehints, `api.rst` coverage,
  missing-glyph font fallbacks, reading real build warnings).
- **`~/.claude/reference/emacs-container-contract.md`** — read **before** creating or
  changing a project's vendored `.emacs.d` (or conforming a new project): the `init.el`
  order and LSP-root pin, the byte-identical `helm.el`/`preferences.el`, the
  package-list tiers, and the known drift. How each `.el` file is written (line 1's
  `lexical-binding` cookie) is `emacs-lisp-coding-standard.md`.
- **`~/.claude/reference/build-time-bind-mounts-for-install-scripts.md`** — read
  **before** adding or changing how a `Dockerfile` brings in an install or build script
  (`RUN --mount=type=bind` per script, not `COPY`): the measured cache behavior, the
  SELinux result, and which files stay `COPY`.
- **`~/.claude/reference/makefile-feature-flag-guards.md`** — read **before** adding or
  changing a run target whose tool exists only when a build-time feature flag was on
  (`make docs`/`jupyter`/`lean`): the preflight guard, flag-echo vs capability probe,
  and the autoconf comparison.
- **`~/.claude/reference/shell-exec-and-container-template.md`** — read when adding or
  conforming a project's `shell-exec` target, or standardizing a project's container
  template: the design and the per-project variations the fleet rollout found.
- **`~/.claude/reference/lean-proof-methodology.md`** — read **before** starting or
  extending a Lean 4 / Mathlib formalization: coordinates first, then leaf constructs,
  and the other transferable lessons.
- **`~/.claude/reference/code-style-conventions.md`** — read when reflowing comments,
  changing a line-length limit, running a formatter over a tree that holds third-party
  code, handling an externally-defined name, naming a loop/iteration variable,
  extracting a function, deciding whether a local earns its name or a helper should be
  nested, choosing total dispatch, or writing a regular expression (the "use your
  discretion" 80-column worked example lives here too).
- **`~/.claude/reference/recursive-design.md`** — read **before** writing or reviewing a
  non-trivial recursion, or choosing a recursion scheme (map/filter/fold as named
  schemes, nil/cons structural recursion, mapping over the tail vs. an accumulator, fold
  direction, the Python no-TCO caveat).
- **`~/.claude/reference/communication-conventions.md`** — read when writing a status
  update, asking a decision question, answering a direct question I will act on,
  creating a task with open questions, or shaping a README.
- **`~/.claude/reference/git-workflow-conventions.md`** — read when staging finished
  work, before the first milestone commit of a task (the message form, the gate at each,
  what to do when a check fails, handing a task to a subagent), and when I ask for a
  squash (the mechanics and the pre-squash harvest).
- **`~/.claude/reference/task-doc-conventions.md`** — read when creating/archiving a
  task, scaffolding step-tasks, or saving/promoting an ad-hoc script (also holds the
  open-issues rule).
- **`~/.claude/reference/reference-doc-conventions.md`** — read when deciding
  task-vs-reference, authoring a reference doc/set, documenting a pinned dependency, or
  running the session-end sweep.
- **`~/.claude/reference/versioning-and-changelogs.md`** — read when comparing/listing
  versions, bumping a version, or maintaining a `CHANGELOG.md`.
- **`~/.claude/reference/codegen-conventions.md`** — read **before** writing a code
  generator, or when tempted to edit a generated file.
- **`~/.claude/reference/porting-with-an-output-oracle.md`** — read **before** verifying
  a port (new front-end, build system, language translation, modernization) by comparing
  outputs: when byte identity is the right bar vs equivalence, forcing the output
  format, one process per case.
- **`~/.claude/reference/cpp-python-bindings.md`** — read **before** binding a C++
  library to Python (nanobind/pybind11): `nm`-check before binding, trampolines, arity
  dispatch, overload order.
- **`~/.claude/reference/cpp-build-modernization.md`** — read **before** porting a C++
  build to Meson, pinning/bumping `-std`, migrating to `enum class`, or adding a
  tree-wide reformat commit (`.git-blame-ignore-revs`); `cpp-ownership-migration.md` is
  the ownership half.
- **`~/.claude/reference/diversion-stack-and-scope.md`** — read when a task spawns a
  prerequisite, a diversion is deepening, or you need the stack's full mechanics.
- **`~/.claude/reference/nested-run-and-gates.md`** — read **before** building/running a
  project's containers nested or calling a change verified;
  **`~/.claude/reference/nested-podman-design.md`** for the flag design/lore and
  **`~/.claude/reference/minimal-nested-images.md`** for the RAM-store / lean-image
  scope.
- **`~/.claude/reference/operating-systems.md`** — read **before** naming a package in a
  `dnf install` list, bumping an image's `FROM` release, or blaming a project for
  something that differs between two images: it indexes one doc per OS release
  (`fedora-45.md`, `fedora-44.md`) with the versions, missing and renamed packages,
  distro patches and upgrade breakages.
- **`~/.claude/reference/sandbox-capability-map.md`** — read **before** concluding "the
  sandbox can't do X," or when you need to know what tools/services/languages the image
  ships.
- **`~/.claude/reference/shell-and-gate-scripts.md`** — read when writing/reviewing a
  gate or format script, writing a Makefile `podman run` target or a script that fetches
  with git, editing a committed script, doing a bulk find-and-fix across many files, or
  a Bash tool command fails with zsh-flavored errors.
- **`~/.claude/reference/script-language-choice.md`** — read when writing a new ad-hoc
  script or `tools/` tool and choosing Bash vs Python, converting a logic-heavy shell
  script to Python, or deciding whether a helper inside a tool earns promotion to a
  shared module (the everyday rule is inline above under "Choosing a script's
  language").
- **`~/.claude/reference/print-debugging.md`** — read **before** hand-instrumenting a
  bug with print/trace statements in an unfamiliar language (also holds the
  instrumentation-driven method).
- **`~/.claude/reference/debuggers-in-containers.md`** — read when gdb or lldb does not
  stop, step or start in a project's container, or when a project ships a debugger: the
  three faults to rule out before blaming address randomization, and the setting that
  goes with the run flags.
- **`~/.claude/reference/claude-config-layering.md`** — read when reasoning about or
  changing how `~/.claude`, auth/login, sessions, or the mounts are assembled.
- **`~/.claude/reference/bluf-bottom-line-up-front.md`** — read when writing a task's
  `## BLUF`.
- **`~/.claude/reference/repo-review-conventions.md`** — read **before** running
  `/audit-repo deep`, or when a repo's `tasks/review/` record is the subject (its
  dimensions, method, layout, lifecycle).
- **`~/.claude/reference/external-source-outlines.md`** — read **before** creating or
  adding to a `tasks/sources/*.toml` outline of an external book, tagging a page with
  `covers:`, citing such a source, or answering "which of its topics have I not
  covered?" (the file format, permanent entry IDs, what may be committed, the
  `source_coverage.py` report).
- **`~/.claude/reference/command-line-cookbook.md`** — read when a question looks like a
  lookup (newest file, biggest directory, who changed a line, which branches are
  unmerged, what is running, a JSON field) and you are about to reason out a pipeline or
  read files to answer it: the one command for each.
- **`~/.claude/reference/token-and-context-economy.md`** — read **before** spawning a
  subagent/fork or a parallel fan-out, or before reading large / vendored / generated
  files; the rules for not burning tokens (the everyday essence is inline above under
  "Token & context economy").

All these paths, and the three `@`-imports below, resolve in the container, where the
Makefile mounts `tasks/reference/` to `~/.claude/reference/`.

`@~/.claude/stack.md` imports the **global diversion stack** (see "The diversion trail"
above), so its current contents are in context at the start of every session — you never
have to remember to open it, and it cannot silently drift out of sync with what we're
actually doing. This is the enforcement the stack always lacked: the trail's rule is
that YOU keep it current unprompted, and auto-importing it makes "is the stack stale?" a
question you can always answer, because the stack is right there. It resolves through
the `~/.claude` mount (`CLAUDE_CONFIG_MOUNT`); the Makefile seeds a starter `stack.md`
if the host has none, so the import never dangles. Keep it SMALL — a breadcrumb trail
that points at task docs, never a task log (a big `stack.md` bloats every session's
context).

Finally, `@~/.claude/ai-coding-conventions.personal.md` imports the **personal overlay**
— the maintainer-specific layer (identity, project→URL mapping, project template,
standing authorizations). The tracked default is blank; `make shell` mounts the host's
`~/.ai-coding-conventions.personal.md` over it, so the conventions above stay portable
while personal specifics layer in per-user. See
`ai-coding-conventions.personal.example.md` and `FORKING.md`.

`@~/.claude/reference/american-english-spelling.md` imports the spelling patterns and
word list behind "Write American English spelling" above.

@~/.claude/stack.md @~/.claude/ai-coding-conventions.personal.md
@~/.claude/reference/american-english-spelling.md
