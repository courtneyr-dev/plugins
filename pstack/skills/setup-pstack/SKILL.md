---
name: setup-pstack
description: Configure which model and effort pstack uses per role, and at what reasoning budget, by rewriting the pack's ~/.claude/skills/poteto-mode/references/models.md. Use for /setup-pstack, "configure pstack models", "pstack budget", or changing pstack's model choices.
---

# Setup pstack

Rewrite the role table in `~/.claude/skills/poteto-mode/references/models.md` (installed: `~/.claude/skills/poteto-mode/references/models.md`).

## Steps

1. **Detect.** The Agent tool's `model` set is `sonnet`, `opus`, `haiku`, `fable`; `effort` is `low`, `medium`, `high`, `xhigh`, `max`. Confirm both against the tool's schema in this session. Two aliases always pass: `inherit` (omit `model` and spawn `general-purpose`; the role runs on the parent session's model) and `counselors` (the slot runs through the counselors skill). Never write a value outside these sets.
2. **Load.** Read the current budget line and table; they are the current state. A role that is not in step 5's defaults, such as `hardest tasks`, `architect runners`, `reflect tooling`, or `why investigators`, is from a retired role. Drop it.

   A table without the `defaults: 3` line comes from an older setup. That setup wrote a row for every role, so some of its values are old defaults, not choices. Before step 3, replace these values:

   - An `arena cross-judge pool` list of exactly one `fable` entry, one `opus` entry, and one `counselors` entry, in any order, takes the role's step 5 list. Fable and Opus are one vendor, so the Fable entry could judge only where the Opus entry also could.
   - A `Budget: unlimited` line becomes `large`, because no role runs above `xhigh`.
   - If the table has no `defaults: 2` line either, an old value is `sonnet, high`, the port of the old `grok-*` default. An old value in `feature`, `refactoring`, `bug-fix`, `perf-issue`, `hillclimb`, or `swarm workers` takes the role's step 5 default. In a panel role (`arena runners`, `arena cross-judge pool`, interrogate reviewers A through C), a list of exactly one `opus` entry and one old value, in either order, takes the role's step 5 list. In any other list, each old value becomes `opus, high`.

   Every other value is the user's choice and stays, including an old value in any other role and every `inherit` or `counselors` value. Tell the user which values you replaced.
3. **Budget, map, and confirm.**

   **(a) Ask for a budget.** Ask with `AskUserQuestion`. Offer these three options with these exact labels, and name the current budget when the table records one. With no budget line, say that `large` matches the skill defaults.

   - `large — xhigh reasoning`
   - `medium — high reasoning`
   - `small — medium reasoning`

   **(b) Apply it.** Build the working table from step 5's defaults, and on a re-run keep any role you changed by model, list, or alias (`inherit`, `counselors`). `fable` is its own model family, apart from `opus` and the other Claude models. Each role has a target effort, which is its default's effort moved by the budget. `large` keeps it, `medium` lowers it one step, and `small` lowers it two steps, on the ladder `xhigh` > `high` > `medium` > `low`. No role runs above `xhigh`, and a target at the bottom of the ladder stays there. Most defaults are at `xhigh`, and each budget label names where those land. Set the `effort` of every Agent entry in the role, panel entries included, to the role's target. If the Agent tool rejects that effort for a model, use the highest effort at or below the target that it accepts, else mark the role as needing a choice. `inherit` and `counselors` entries do not change. So `medium` turns `opus, xhigh` into `opus, high` and `opus, high` into `opus, medium`, and `small` turns them into `opus, medium` and `opus, low`.

   **(c) Show the roles and confirm.** Show every role with its model and effort. Also list each role step 2 dropped. Ask with `AskUserQuestion` whether to keep the table or change specific roles, offering efforts at `xhigh` or below. Panel roles (arena runners, arena cross-judge pool, interrogate reviewers) hold lists; one Agent call per entry, aliases included, so list length sets the fan-out. Arena runs one judge from its cross-judge pool. It tries only entries from a vendor other than the parent's, in list order, so order the pool by preference. Fable and the other Claude models are one vendor, and every Agent model is Claude, so only a `counselors` entry qualifies. An `inherit` entry never judges. `swarm workers` is the default for every worker unless a race names another per arm.
4. **Validate.** Every model and effort must be in step 1's sets, and every effort at `xhigh` or below; aliases pass. Otherwise stop and ask again.
5. **Write.** Rewrite the whole table so re-runs stay idempotent, with a `defaults: 3` line and a budget line above it that names the chosen label and the effort that label names (`Budget: large (xhigh)`); keep the header and notes. The defaults, one row per role:

   | Role | Default |
   |---|---|
   | code, feature, refactoring, bug-fix, perf-issue, hillclimb | `opus`, `xhigh` |
   | prose, judgment | `opus`, `xhigh` |
   | arena runners | 1. `fable`, `high`. 2. `opus`, `high` |
   | arena cross-judge pool | 1. `opus`, `high`. 2. `counselors` |
   | interrogate reviewers A, B, C | A. `fable`, `high`. B. `opus`, `high`. C. `counselors` |
   | swarm workers | `opus`, `high` |
   | recall miners | `haiku`, `medium` |
   | trail reviewer | `counselors` |

   Upstream's third panel entry, `gemini-4-neon-xhigh`, has no Agent model. It becomes `counselors` (the Gemini CLI) where the slot judges or reviews, and runner panels drop it.
6. **Confirm.** Report the written table. Skills read it on each run; no restart.
7. **Offer verification.** If the project has no `verify-*` skill or harness, offer once to generate one with `/create-verification-skill`.
8. **Offer formal verification.** If the project has no formal verification skill (a project skill that runs a model checker, a proof, or another verifier against the code), offer once to generate one with `/create-formal-verification-skill`, so agents can prove a key property of the code holds in every case in scope, not only the cases tests reach. On no, move on without pushing.
