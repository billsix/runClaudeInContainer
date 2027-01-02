# The Python standard: no keyword argument that only repeats the variable's name

**Status:** decided, not started — **do not start until the maintainer says so**; he is
waiting for the work in geometricalgebra and impo to be finished (William Emerison Six
<billsix@gmail.com>, 2027-01-02)

**Priority:** 3

**Difficulty:** 3

**Created:** 2027-01-02 (William Emerison Six <billsix@gmail.com>)

**Next:** `tasks/python-superfluous-keyword-arguments-fan-out.md`, which applies the
rule to the projects and is not started until the maintainer says so explicitly.

## BLUF

Add a rule to `tasks/reference/coding-standards/python-coding-standard.md`: **do not
pass an argument by keyword when the keyword only repeats the variable's name.** Write
`checks.doubling_the_counts(double, p, a, b)`, not
`checks.doubling_the_counts(double=double, p=p, a=a, b=b)`. Do not force callers into it
either: no bare `*` in a definition without a reason. **Keywords that say something
stay, and are wanted:** `project(onto=a)`, `reject(away_from=a)`. Done means the rule is
in both sandboxes' copies, byte-identical, and nothing else in the standard contradicts
it.

## Context

**What the maintainer asked for** (2027-01-02): abstain from keyword arguments "when
they are superfluous"; in the call above "each of those keywords being explicit adds
nothing, if anything, it's distracting". When Python itself requires the keyword, `a=a`
is right.

**The standard is edited here first.** github.com/billsix/runCrushInContainer holds a
byte-identical mirror and has this task under the same name.

**What the standard says now** (find each by its words, not its line):

- "Idioms": "keyword args at call sites for meaning". It stays true, and needs the
  limit.
- "Protected terse names": call a name such as `m` or `b` "by keyword in teaching code
  (notebooks, docstrings) so the link is visible at the point of use".
- `tasks/reference/coding-standard-checks/python.md` has a row for the first of these.

**Python needs the keyword in three cases:**

1. The parameter comes after a bare `*` or after `*args` in the definition
   ([PEP 3102](https://peps.python.org/pep-3102/)).
2. An argument before it in the call is already a keyword: "In a function call, keyword
   arguments must follow positional arguments"
   ([tutorial](https://docs.python.org/3/tutorial/controlflow.html#keyword-arguments)).
3. A parameter before it is left at its default.

**In the maintainer's example it was case 1, and by our own doing:**
`doubling_the_counts` is defined as `def doubling_the_counts(*, double, p, a, b)`. The
star has no reason there. In geometricalgebra 158 such functions of our own are called
with `name=name`, so a rule about calls alone would change little in the notebooks.

## Research (2027-01-02)

No page that was read states this rule, and no ruff rule checks it. The sources
disagree, which is why the rule needs its limits.

**For it:**

- [PEP 570](https://peps.python.org/pep-0570/), on `add_to_queue(item)`: "A keyword
  argument provides minimal benefit and also limits the future evolution of the API."
  Its recap: positional "if names do not matter or have no meaning, and there are only a
  few arguments".
- [PEP 736](https://peps.python.org/pep-0736/) proposed `f(x=)` for `f(x=x)`, because
  the form "can become needlessly repetitive and verbose". Its counts: 16% of all
  keyword arguments in Polars and Rich, 28% in FastAPI, 45% in HTTPX. The Steering
  Council
  [rejected it](https://discuss.python.org/t/pep-736-shorthand-syntax-for-keyword-arguments-at-invocation/43432/222)
  on 2025-03-13 (not "a high enough payoff"), so no shorter spelling is coming.
- Alex Hall,
  [python-ideas, 2020-04-17](https://mail.python.org/archives/list/python-ideas@python.org/message/KUYBMVMYRTHCHE3PCO6TTGILYA4UC5AN/):
  `keyword=keyword` "instead of just 'keyword' [...] that's not adding much
  information".

**Against it:**

- Steven D'Aprano, in the same thread: "It is adding the critical information: which
  parameter gets assigned the specified value."
- PEP 736: keywords "minimise the risk of inadvertent transposition". Two arguments of
  one type in the wrong order raise no error.
- Anders Hovmöller,
  [python-ideas, 2018-09-14](https://mail.python.org/pipermail/python-ideas/2018-September/053428.html):
  "Keyword arguments fail fast and cleanly with signature changes".
- ruff [FBT003](https://docs.astral.sh/ruff/rules/boolean-positional-value-in-call/)
  wants a boolean passed by keyword;
  [PLR0917](https://docs.astral.sh/ruff/rules/too-many-positional-parameters/) calls
  positional arguments "more error-prone" in a function with more than five.

Google's Python style guide does not address it.

## Draft of the rule

> ### A keyword that repeats the variable's name is left out
>
> `f(a, b)`, not `f(a=a, b=b)`: the variable already says what the value is. A keyword
> is for a value that does not say it: a literal (`scale=0.7`), an expression, or a
> variable with another name (`onto=plane`).
>
> - **A keyword that says the argument's role stays**, whatever the variable is called:
>   `project(onto=a)`, `reject(away_from=a)`, and also `project(onto=onto)`. It reads as
>   part of the sentence, and it tells two vectors apart. A definition may force such a
>   keyword with a bare `*`.
> - **Python may need it.** After a keyword every argument is a keyword, and so is one
>   that follows a parameter left at its default: `f(a, scale=0.7, b=b)`. Do not reorder
>   a signature only to avoid that.
> - **Do not force it.** A definition has a bare `*` only with a reason: a boolean or an
>   option that would be unreadable by position, or two parameters of one type whose
>   order a caller could not guess.
> - **Before removing one, read the signature.** The value must land on the same
>   parameter, and swapping two vectors raises no error.

The rule also states the three limits under Decisions: constructors of records, ePiX
figure files, and protected names.

## Plan (after the maintainer's word)

1. Put the rule in the standard after "Idioms", and the limit in the two places that
   speak of keywords now.
2. One line in "A wrapped call stacks its arguments one per line", if its example shows
   `name=name`.
3. Update the row in `coding-standard-checks/python.md`: a program can check this one
   (find the definition, compare the order).
4. Copy to runCrushInContainer and `cmp`. Run both format gates.
5. Our own code in the two sandboxes (17 such arguments) is part of the follow-up.

## Decisions

- William Emerison Six <billsix@gmail.com>, 2027-01-02: **the rule covers the
  definitions we write**, and `doubling_the_counts` does not need its bare `*`.
- William Emerison Six <billsix@gmail.com>, 2027-01-02: **this is not a rule against
  keyword arguments.** "Keyword arguments are great, especially stuff like project onto,
  and reject away from, I love them." The rule removes only a keyword that repeats the
  variable's name and says nothing more.
- William Emerison Six <billsix@gmail.com>, 2027-01-02, took the recommendation in each
  of the three questions:
  1. **Constructors of records keep their field names**:
     `TgaImage(width=width, height=height, channels=channels)`. A record often has many
     fields of one type, and a field added in the middle would silently shift the rest.
  2. **ePiX figure files are a named exception**: geometricalgebra's
     `tools/check_epix_keywords.py` keeps demanding a keyword for every argument. A call
     **to** a figure in a notebook cell follows the new rule.
  3. **Protected names keep the keyword in teaching code**: `translate(b=b)` shows the
     link to `f(x) = m*x + b`.
- He also approved adding the rule to the standard, **but not yet**: see the status.

## Open questions

None. It waits for his word.
