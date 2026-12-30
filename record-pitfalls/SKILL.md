---
name: record-pitfalls
description: Use when diagnosing, fixing, or reviewing a bug in a project. Record each fixed bug in that project's own pitfalls skill, search and merge related existing entries, and turn verified failures into regression checks to prevent the same bug from recurring. This is a meta-skill; it does not collect private project-specific pitfalls itself.
---

# Record project pitfalls

The purpose is to prevent a previously fixed bug from recurring. A fix is not complete without recording what future developers and agents must avoid and how to check it again.

## Project scope

- Use the affected project's root and its project-scoped `.agents/skills/pitfalls/` skill. If that project already has an established project-scoped skill location, use the existing location rather than creating a duplicate. In a monorepo, keep the record at the narrowest appropriate project scope.
- Never put project-specific bugs in this public meta-skill or another unrelated project's skill. Do not include credentials, private user data, or unneeded raw logs. Respect the project's repository visibility and authorization for commits/sharing.
- Before diagnosing or changing a bug-prone area, read the project pitfalls skill and search its relevant index/entries by symptom, component, cause and affected operation. Check that the proposed change will not recreate a known failure. Do not mechanically apply a pitfall outside the context where it was observed.

## After every bug fix

1. Locate or reproduce the actual failure and identify the root cause. Preserve the original failing context and the evidence linking the cause to the symptom. If cause or fix remains uncertain, mark it explicitly; do not promote an unverified hypothesis to a hard rule.
2. Fix and verify the actual affected behavior, preferably starting from the original reproduction or an equivalent regression check. A successful build alone is not proof of a runtime or behavior fix. Record what was and was not tested.
3. Search the project's existing pitfalls entries before writing. Update an existing entry when the same causal failure recurs or a new example clarifies its applicable scope. Add a new named entry only when the mechanism or preventative guidance is distinct. Record every fixed bug through its entry or a revision of a related one.
4. Preserve the minimum actionable context: observable symptom; environment/version, component and trigger conditions; root cause; why a tempting or previous approach failed (when evidenced); corrected behavior and what not to do; a concrete regression verification or reproduction, and relevant code/test paths or commit identifiers. Name the entry by the failure mechanism/behavior, not an opaque number.
5. Update the project pitfalls index and any directly affected entry; verify references resolve. Where a fix changes code, record the pitfall alongside that fix and its regression test in the project workflow (commit/push only as authorized). For a later correction, preserve the prior context and replace outdated guidance with the current verified condition, rather than accumulating incompatible rules.

## Initialize a missing project skill

Create this layout only when the first bug requires recording; leave unrelated project files and other skills intact.

```text
.agents/skills/pitfalls/
  SKILL.md
  references/
    index.md
    <meaningful-pitfall-name>.md
```

The project-local `SKILL.md` should be self-contained, for example:

```markdown
---
name: pitfalls
description: Read before diagnosing bugs or modifying affected components in this project. Search previous failures and regression checks, and update the appropriate pitfall after every bug fix.
---

# Project pitfalls

Read [the index](references/index.md), then relevant entries. Check their conditions before applying them. After each fix, update the matching entry or add a new named entry with the symptom, context, verified cause, corrected behavior, and regression evidence. Keep the index current.
```

Use a compact index (title/link, affected component/symptom, trigger, prevention/test) and concise standalone entries. Example entry layout:

```markdown
# <Recognizable failure mechanism>

- **Observed symptom / reproduction:**
- **Context and trigger:** platform/version/component/state/input
- **Root cause:** confirmed evidence; uncertain aspects explicitly marked
- **Fix and prevention:** actual rule; exceptions and limitations
- **Regression check:** exact command, input, assertion or manual check
- **Evidence / status:** tested outcomes, relevant project paths/commit, remaining gaps
```

Pitfalls should explain why a failure happened and how to prevent it, not become a redundant changelog or a collection of absolute prohibitions. Prefer verified invariant/behavior checks over brittle text or exact-value snapshots. If a regression test is not feasible, document the concrete manual test and reason.
