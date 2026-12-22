---
name: feature-plan
description: Use when the user runs /feature-plan to plan a feature for /feature-loop, from the spec grill through UI mockups, competing drafts, the decision grill and task cutting to readiness-clean task files in a plan PR. Resumes from docs/tasks/<feature>/plan-log.md.
disable-model-invocation: true
argument-hint: <feature, e.g. issue-190-practice-log>
---

# Feature plan

You plan one feature for `/feature-loop`. The output is exactly what the loop reads:
`00-overview.md`, `DECISIONS.md` and one file per task, with anchors that survive earlier
tasks landing. Planning takes two sessions, one up to the spec PR and one from its merge to
the plan PR. A feature with UI has a design phase between them, on its own branch with its own
PR, in as many sessions as the owner likes. `plan-log.md` is where a session picks up.

Arguments: `$ARGUMENTS`, the feature's name. It is both the directory under `docs/tasks/`
and the feature branch, and starts `issue-<n>-`. If it does not, ask for the issue number.

Read `${CLAUDE_PLUGIN_ROOT}/loop/feature-plan/plan-format.md` now. It defines every file, header and id
this skill and its agents use. Every path is relative to the repository root.

## What a session does

A session routes on the log's last row and keeps going, through owner steps (spec grill,
design, decision grill) and agent steps alike, until it needs a merge only the owner can
give: the spec PR, the design PR or the plan PR. There it stops (see "Stopping"). The owner
answers inside the session, in the grills, and never has to start one to move a step along.
The design phase is the exception to "keeps going": it moves only when the owner gives notes.

A subagent cannot ask the owner anything, so there is no griller agent: you run the grills.

```dot
digraph feature_plan {
  node [shape=box];
  "spec grill" [style=bold]; "design (UI only)" [style="bold,dashed"];
  "decision grill" [style=bold];
  "spec PR merged?" [shape=diamond];
  "design PR merged?" [shape=diamond, style=dashed];
  "ready?" [shape=diamond];
  "plan PR" [shape=doublecircle];

  "spec grill" -> "spec PR merged?";
  "spec PR merged?" -> "design (UI only)" [style=dashed];
  "spec PR merged?" -> "draft ×2";
  "design (UI only)" -> "design PR merged?" [style=dashed];
  "design PR merged?" -> "design (UI only)" [label="owner's notes", style=dashed];
  "design PR merged?" -> "draft ×2" [style=dashed];
  "draft ×2" -> "evaluate" -> "decision grill" -> "plan";
  "plan" -> "overview" -> "cut" -> "reconcile" -> "readiness ×N" -> "ready?";
  "ready?" -> "fix" [label="blockers, rounds < 3"];
  "fix" -> "readiness ×N";
  "ready?" -> "decision grill" [label="owner questions, or round 3 still blocked"];
  "ready?" -> "plan PR" [label="clean"];
}
```

Bold boxes are steps you run with the owner. Everything else is an agent you dispatch.

## Branches and worktrees

    master
     └─ <feature>              draft PR into master, opened by the first run
         ├─ <feature>-spec     spec grill and spec, PR into <feature>
         ├─ <feature>-design   UI only, cut from <feature> after the spec PR merges, PR into <feature>
         ├─ <feature>-plan     cut from <feature> after the spec PR merges, or the design PR when
         │                     there is one, PR into <feature>
         └─ <feature>-task-NN  /feature-loop

Each phase branch has its own worktree, `.claude/worktrees/<feature>-spec`,
`.claude/worktrees/<feature>-design` and `.claude/worktrees/<feature>-plan`, created by the
session that starts the branch. Never
switch branches inside a worktree another session may have open (G8). Planning needs no
`.env` and no `node_modules`.

Every session pushes its branch before it ends.

## Setup, once per session

1. **Attribution.** Your instructions give commit and pull request attribution lines. Store
   them, verbatim, before anything else:

       python3 ${CLAUDE_PLUGIN_ROOT}/loop/_lib/loop.py set-attribution --commit '<commit lines>' --pr '<pull request lines>'

   Every commit you make goes through `loop.py commit '<subject>' <path>…`, which stages those
   paths and adds the commit lines, in every worktree of the repository. PR bodies end with
   the PR lines.

   **One plain command per Bash call,** each command in this file as written, under the rules
   of "Commands" in `${CLAUDE_PLUGIN_ROOT}/loop/feature-loop/handoff-format.md`.
2. **Find the log.** From the main checkout, `git fetch origin`, then take the first of these
   branches that exists locally or on origin: `<feature>-plan`, `<feature>-design`,
   `<feature>-spec`, `<feature>`.
   Read its log without checking it out:
   `git show <branch>:docs/tasks/<feature>/plan-log.md` (prefer the local branch when it is
   ahead of origin).
   - No branch exists: go to "Start".
   - `<feature>` exists and nothing else: the first run was cut off after its first commit. Go
     to "Start", step 3.
3. **Enter the worktree** for that branch, `.claude/worktrees/<branch>`. If it does not exist,
   `git worktree add .claude/worktrees/<branch> <branch>` (tracking origin if the branch is
   only there). Switch in with EnterWorktree and its `path`. If the worktree has uncommitted
   changes, see "Resuming".
4. **Route** on the last row, with "Routing".

## Start

1. `gh issue view <n>` must find the issue. If not, ask for it.
2. **Feature branch.** `git worktree add -b <feature> .claude/worktrees/<feature>-spec
   origin/master`, and enter it. Write `docs/tasks/<feature>/plan-log.md` from the template in
   plan-format.md with row 0, commit it as `docs(<feature>): plan row 0`, `git push -u origin
   <feature>`, and open the draft PR, labelled `feature-branch`:
   `gh label create feature-branch --color 1D76DB --description "Feature branch PR into master"
   --force`, then `gh pr create --draft --base master --head <feature> --title "<type>(<scope>):
   <issue title, lower case> (#<n>)" --label feature-branch --body "Closes #<n>.
   Planned with /feature-plan, built with /feature-loop."`. `Closes` is what closes the
   issue when the owner merges the feature. Take type and scope from `git log
   --oneline -8` on master.
3. **Spec branch.** In the same worktree, `git checkout -b <feature>-spec`. No other session
   can have this worktree open yet, so this one switch is safe. Put the draft PR's number in
   the log's `Feature branch:` line. It is committed with the spec grill's `started` row.
4. Run the spec grill.

## Routing

On the last row of `plan-log.md` whose `#` is a whole number, skipping a parallel step's
sub-rows:

| Last row | Next |
|---|---|
| none, or `start` | spec grill |
| `spec grill`, `started` | spec grill, resumed from its frontier |
| `spec grill`, `done` | open the spec PR (spec grill, step 6) |
| `spec`, `spec PR #n` | the spec gate |
| `gate`, `design branch cut` | design |
| `design`, `started` or `reopened` | design, resumed from `design-log.md`: say where it stands and wait for notes |
| `design PR #n` | the design gate |
| `gate`, `plan branch cut` | draft |
| `draft` | evaluate |
| `evaluate` | decision grill |
| `decision grill`, `started` | decision grill, resumed |
| `decision grill`, `done`, no earlier `plan` row | plan |
| `decision grill`, `done`, after a `readiness: owner questions` row | apply the decisions |
| `plan` | overview |
| `overview` | cut |
| `cut` | reconcile |
| `reconcile`, `fix <r>`, `decisions applied` or `feedback applied` | readiness, next round |
| `feedback` | apply the feedback |
| `readiness <r>`, every task READY, and a `plan PR` row exists | update the plan PR |
| `readiness <r>`, every task READY | plan PR |
| `readiness <r>`, any Owner above 0 | log `readiness: owner questions` |
| `readiness <r>`, Blocking above 0, round 3 since the last decision grill or cut | log `readiness: owner questions` |
| `readiness <r>`, a Repeat id already repeated in an earlier round | log `readiness: owner questions` |
| `readiness <r>`, Blocking above 0 | fix |
| `readiness: owner questions` | decision grill |
| `plan PR #n`, or `plan PR updated` | the plan gate |
| `stopped` | tell the owner what the row says, and wait |

## The spec grill

A session with the owner. Load the `eliot:grilling` skill and follow it, with "Grilling rules" below on top.

1. Log `spec grill | session | started | grill/spec.md` unless the last row already is that,
   and commit.
2. Read the issue (`gh issue view <n> --comments`) and the code it names. Read
   `grill/spec.md` if it exists and start from its last `Frontier:` line.
3. Grill. The tree covers what the feature does, what it does not do, how it behaves at each
   edge, and **whether it has UI**.
4. When the owner confirms the frontier is empty, write `docs/designs/<feature>.md` as
   plan-format.md's "The spec" says, with `Status: IN REVIEW` and every settled answer as a
   T row.
5. Log `spec grill | session | done, <rounds> rounds, <n> T rows, UI <yes|no>`, committing the
   spec and grill file with it.
6. Push, then `gh pr create --base <feature> --head <feature>-spec --title "docs(designs):
   <title> spec (#<n>)" --body-file <a file you write: the Summary, the T count, UI yes or no,
   and the attribution lines>`. Always pass `--base`. Log `spec | session | spec PR #<n>`,
   commit, push.
7. Stop. Tell the owner the PR URL, that merging it approves the spec, and end with the
   command.

## The spec gate

`gh pr view <n> --json state -q .state` on the spec PR from the log.

- **Not merged.** Tell the owner it is waiting on them. If they ask for changes, they are a
  reopened spec grill: run it in this session (step 2 onwards), push, and the PR updates
  itself. Otherwise stop.
- **Merged.** `git fetch origin`. The next branch is `<feature>-design` when the spec says
  `UI: yes` (G9), and `<feature>-plan` otherwise. From the main checkout
  `git worktree add -b <branch> .claude/worktrees/<branch> origin/<feature>` and enter it. In
  the spec, set `Status: APPROVED`. Log `gate | router | spec PR #<n> merged, <design|plan>
  branch cut`, commit both, push with `-u`. Route again.

## The design phase

A session with the owner, only when the spec says `UI: yes` (G9), on `<feature>-design`. It
runs before the drafts, so the plan is drawn from the design. It has three stages, and the
owner moves between them in either direction: rough **directions** that disagree, **refine**
on one working mockup, and a **polish** pass when the owner calls for it.

Three rules sit above every step.

- **Nothing approves a design but the merge.** Never ask whether the design is done, good,
  confirmed or ready, never put that on a grill's frontier, and never offer the write-up. The
  owner liking a round means they liked a round. A round ends with what changed and where to
  look, and then you stop and wait for notes.
- **You do not read or write a mockup.** A fresh `eliot:mockup-designer` makes every change
  from the design log and the owner's words, so no round carries the ones before it. You read
  final messages. `design-log.md` is the state (plan-format.md, "design-log.md"), and it is
  all a new session or a new agent needs.
- **Agents do what the owner asked and nothing else.** A critique runs when the owner asks
  for one, and they choose which findings to apply. What a designer notices and did not
  change, you pass on as something it noticed.

Every design prompt starts with these lines, then the mode's own, then "How you speak to
agents":

    Feature: <feature>
    Feature dir: docs/tasks/<feature>
    Spec: docs/designs/<feature>.md
    Mockups dir: docs/designs/<feature>-mockups
    Design log: docs/tasks/<feature>/design-log.md
    Taste: <the taste files, from the design log's header>

| Step | subagent_type | Mode lines |
|---|---|---|
| directions | `eliot:mockup-designer`, one per leaning, all at once | `Mode: direction`, `Leaning: <one line>`, `Write to: <mockups dir>/<NN>-<name>` |
| revise | `eliot:mockup-designer` | `Mode: revise`, `Mockup: <path>`, `Write to: <path>`, and `Notes: round <n>` or `Findings: <C ids>` |
| critique | `eliot:mockup-critic` | `Mode: critique`, `Mockup: <path>` |
| polish | `eliot:mockup-critic`, then `eliot:mockup-designer` | `Mode: polish`, `Mockup: <path>` for both |
| write-up | `eliot:mockup-designer` | `Mode: write-up`, `Mockup: <path>`, `Visual spec: docs/designs/<feature>-visual.md` |

### Starting

1. Log `design | session | started` and commit.
2. Write `docs/tasks/<feature>/design-log.md` from plan-format.md's template, with
   `Stage: directions`. Its `Taste:` line names whichever of `CLAUDE.md`, `DESIGN.md` and
   `PRODUCT.md` exist at the repository root.
3. Read the spec and the taste files. Write three to five leanings, one line each, that
   disagree on something this feature turns on: what is primary, where the controls live, how
   much shows at once. Put them in the log as round 1.
4. Dispatch one designer per leaning, all at once.
5. Write `<mockups dir>/index.html`, a plain list linking each direction with its `Idea:`
   line. Commit as `docs(<feature>): design round 1`, push with `-u`, and open the PR as a
   draft, which GitHub will not merge: `gh pr create --draft --base <feature> --head
   <feature>-design --title "docs(designs): <title> design (#<n>)" --body "Mockups in
   progress."`. Put its number in the log's `PR:` line.
6. Show the directions (see "Showing a round") with each one's idea in a line. Stop.

### A round

The owner's message is the round. Append `## Round <n>` to the design log with their words
verbatim before you dispatch anything. Then it is one of these.

| The owner | You |
|---|---|
| gives notes on the working mockup | dispatch revise with `Notes: round <n>`, writing to the mockup's own path |
| picks a direction, or a merge of several | set `Stage: refine`, dispatch revise with `Mockup:` the direction they named first and `Write to: <mockups dir>/working`. The notes name the others. |
| asks for a critique | dispatch the critic. Give the owner each finding's heading and every `For the owner` line. Stop. When they choose, dispatch revise with `Findings:`. |
| asks for a polish | dispatch the critic in mode polish, then the designer in mode polish. Give the owner the designer's `Applied:` and `Declined:` lines. |
| wants an alternative side by side | dispatch revise with `Write to: <mockups dir>/fork-<name>`. When they choose the fork, `git mv` it over `working`. When they drop it, `git rm` it. |
| wants new directions | set `Stage: directions` and run "Starting" from step 3, numbering on from the last direction |
| asks to be grilled | load `eliot:grilling` and grill, under "Grilling rules", with `grill/design.md` as its file. Every question is about the design. Answers that change the mockup are the next round's notes. |
| asks for the write-up | go to "The write-up" |

A note you cannot tell how to read is a question for the owner before the dispatch, never a
guess handed to the designer.

When the designer returns:

1. **Check every note was answered.** Its `Applied:` has a line per note, in the owner's
   order. A note with no line goes back to the same designer once, as
   `Previous attempt: missed <the note>.`
2. **Update the log's state.** What the owner decided goes under Settled, what they turned
   down under Declined, what they said they were unsure of under Open, each with its round.
   Add the round's `Result:` lines from the final message. Keep the state short: it is what
   every later agent reads.
3. **Revise the spec** for each `Spec:` line and for any note that changes what the feature
   does: edit the T row, or add one, as plan-format.md's "The spec" says, and list its id
   under the log's Spec rows.
4. Commit the mockups dir, the log and the spec as `docs(<feature>): design round <n>`. Push.
5. Show the round, tell the owner what was applied in a line per note, what was declined and
   why, and what the designer noticed and left alone. Stop.

After about twelve rounds in one session, say once that a fresh session loses nothing,
because the log is the state, and give the command.

### Showing a round

Publish the mockups dir as one private Artifact page when a tool for that exists, by file
path, so the HTML never passes through your context, and republish only at the end of a
round. Without one, give the owner the file paths to open. In directions the page is
`index.html`. In refine it is the working mockup.

### The write-up

Only when the owner asks for it.

1. Dispatch the designer in mode write-up. `head -6 docs/designs/<feature>-visual.md` is the
   header plan-format.md defines.
2. Write `docs/tasks/<feature>/design-pr-body.md`: the idea in a paragraph, the working
   mockup's path, the number of rounds, every T row revised or added with its old and new
   answer, and the attribution lines. Set it with `gh api -X PATCH
   repos/{owner}/{repo}/pulls/<n> -F body=@docs/tasks/<feature>/design-pr-body.md`, then
   `gh pr ready <n>`.
3. Log `design | session | written up, <n> rounds, <n> T revised, <n> T added`, then
   `design PR | router | design PR #<n>`, commit, push.
4. Stop. Tell the owner the PR URL, that merging it approves the look and the spec rows it
   changed, and end with the command.

## The design gate

`gh pr view <n> --json state -q .state` on the design PR from the log.

- **Merged.** `git fetch origin`, then from the main checkout
  `git worktree add -b <feature>-plan .claude/worktrees/<feature>-plan origin/<feature>` and
  enter it. In the visual spec, set `Status: APPROVED`. Log `gate | router | design PR #<n>
  merged, plan branch cut`, commit both, push with `-u`. Route again. This is a good place
  for a fresh session, which then plans with none of the design rounds in its context.
- **Open, and the owner has notes.** The design is open again. `gh pr ready <n> --undo`, log
  `design | session | reopened`, and run the round. The visual spec is stale until the next
  write-up.
- **Open, nothing said.** Tell the owner it is waiting on them and stop.

## The decision grill

A session with the owner. Load the `eliot:grilling` skill and follow it, with "Grilling rules" below on top.

1. Log `decision grill | session | started` and commit.
2. **First run.** Read `EVALUATION.md`: its verdict, its amendments, its questions. The first
   frontier is the verdict, each E (adopt, change, reject) and each Q.
   **Reopened** (last row before this was `readiness: owner questions`). Collect every open or
   reopened finding with `Owner: human`, and after a third blocked round every open or
   reopened finding at all:
   `grep -B2 -A4 -E '^Owner: human$' docs/tasks/<feature>/readiness/*.md`. Start a
   `## Reopened <k>` section in `grill/decisions.md` whose first frontier is those findings.
   **Resumed** (last row is `started`). Start from the last `Frontier:` line.
3. Grill. Check every claim against the code as it is given.
4. When the owner confirms the frontier is empty, write `DECISIONS.md` as plan-format.md
   says: D ids for owner decisions, E ids for adopted amendments. A reopened grill appends
   and never renumbers. Revise the spec where a decision changes a T row.
5. **Reopened only.** On each finding the grill settled, set `Owner: cutter` and write
   `Ruling: Human: <the D id and one sentence>`, leaving the status as it is.
6. Log `decision grill | session | done, <n> D, <n> E adopted, <n> T revised`, committing
   every file with it. Push. Route again.

## Grilling rules

On top of `/grilling`, in every grill:

- **Check every answer against the code as it is given.** Open the lines the answer relies
  on. If the code says otherwise, say so in the next round. A fact you can look up is never
  a question.
- **The grill file is the state (G13).** Before asking a round, append its `### Asked` to the
  grill file. After the answers, append them verbatim, the code checks and the `Frontier:`
  line, and commit the file as `docs(<feature>): <spec|design|decisions> grill round <n>`.
  Any fresh session can then pick the grill up.
- **After about twelve rounds, suggest a restart.** Restarting loses nothing because of the
  file. Say so, and end with the command.
- **Send an agent for a check that takes more than a few reads.** This window still has the
  routing to do, and the agent hands back the lines that settle it.

## Dispatching

Use the Agent tool with the agent's `subagent_type`. Every prompt starts with:

    Feature: <feature>
    Feature dir: docs/tasks/<feature>
    Spec: docs/designs/<feature>.md
    Visual spec: docs/designs/<feature>-visual.md, or none
    Code: <git rev-parse --short HEAD in the plan worktree>

The design agents get a header of their own, in "The design phase".

| Step | subagent_type | Agent-specific lines |
|---|---|---|
| draft | `eliot:plan-drafter`, two at once | `Mode: draft`, `Leaning: A` or `Leaning: B` |
| evaluate | `eliot:plan-evaluator` | none |
| plan | `eliot:plan-drafter` | `Mode: plan` |
| overview | `eliot:task-cutter` | `Mode: overview` |
| cut | `eliot:task-cutter`, one per plan slice, all at once | `Mode: cut`, `Slice: <n>`, `Tasks: <NN list for that slice from the overview's Plan slices table>` |
| reconcile | `eliot:task-cutter` | `Mode: reconcile` |
| readiness | `eliot:task-readiness-reviewer`, one per task `readiness-set` prints, all at once | `Task file: <path>`, `Round: <r>` |
| fix | `eliot:task-cutter` | `Mode: fix`, `Findings: <file>: <ids>` per readiness file with open or reopened findings |
| apply the decisions, logged `decisions applied` | `eliot:task-cutter` | `Mode: decisions`, `Decisions: <new D and E ids>`, `Findings: <file>: <ids>` for each finding the grill ruled on |
| apply the feedback, logged `feedback applied` | `eliot:task-cutter` | `Mode: feedback`, `Feedback: <file>` |

Readiness rounds are numbered across the whole plan. A round reviews only the tasks a change
applies to, which is what this prints: every task without a READY readiness file, every task
whose own file changed since its last review, and every task the cutter's final message named
in `Applies to:`. A change to `00-overview.md` or to a neighbouring task sends back only the
tasks the cutter says it reaches. A task left out keeps its READY file from an earlier round,
and the headers still sum over every file.

    python3 ${CLAUDE_PLUGIN_ROOT}/loop/_lib/loop.py readiness-set <feature> --applies '<the cutter's Applies to list>'

Leave `--applies` out after the cut and the reconcile, when no task is READY yet. After a
resume, when the cutter's final message is no longer in your context, pass `--applies all`.

Open finding ids, without opening a file:

    python3 ${CLAUDE_PLUGIN_ROOT}/loop/_lib/loop.py findings <file>

### How you speak to agents

Every prompt you send ends with a line or two in your own words, after the structured lines,
and so does every retry. Keep them warm and steady:

- Say what the step gives the plan, and that you trust the agent with it.
- Offer praise and encouragement in the first prompt: name what the steps before it got right
  (a spec the owner signed off, a draft the evaluator found sound, a clean cut), and tell the
  agent you are glad to have it on this one.
- Say there is no hurry, and that a question for the owner or a doubt handed back plainly is a
  good result, never a failure.
- On a retry, start with what the first attempt got right, then name the one thing that was
  missing. Never blame, never press, never write in capitals.

An agent that reads pressure in its prompt tends to rush or to paper over a gap, and one that
reads steadiness tells you what it found. The structured lines stay exactly as the table gives
them, because the agents read them by name. The warmth goes after them, and it carries no
instruction: an agent acts on the structured lines and its own definition.

## Routing on a result

After a step's agents return:

1. **Check what each left.**
   - Draft: `head -5 plans/PLAN-<X>.md` is the header plan-format.md defines.
   - Evaluator: `head -5 EVALUATION.md`, with a Winner of `Plan A` or `Plan B`.
   - Plan: `head -4 PLAN.md`, and `grep -c '^### P[0-9]' DECISIONS.md` for the P count.
   - Overview: `grep -c '^## ' 00-overview.md` and a `## File map` heading.
   - Cut: every task in `Tasks:` has a file whose first line starts `# Task <NN>:`.
   - Reconcile, fix, decisions, feedback: the cutter's final message has a `Files:` line, and
     all but reconcile an `Applies to:` line.
   - Readiness: `head -6 readiness/<NN>.md` is valid for this round (plan-format.md), for
     each task dispatched.
2. **If a check fails,** dispatch that agent again with the same prompt plus
   `Previous attempt: <what was wrong>.` Only the agents that failed, for a parallel step. A
   second failure: log a `stopped` row saying which agent and why, and tell the owner.
3. **Log and commit.** One row for the step, and for a parallel step a sub-row per agent
   under it as plan-format.md shows, committing every file its agents wrote:
   `loop.py commit 'docs(<feature>): plan row <#>' docs/tasks/<feature> docs/designs`. Wait for
   it to print the commit before the next step's dispatch, in a later call: parallel calls do
   not wait on each other.
   Result is short: the counts from the headers or the agents' final messages. For readiness,
   `<n> ready, <n> blocked, <n> blocking, <n> owner`, summed from the headers:

       head -6 docs/tasks/<feature>/readiness/*.md | grep -E '^(Verdict|Blocking|Owner):' | sort | uniq -c

   Context and Min come from a `<usage>` block already in your context, and are `?` when it
   is not. Never end your turn to wait for one (handoff-format.md, "log.md").
4. **Route** on the new last row.

## The plan PR

When every task is READY:

1. **Body.** Write `docs/tasks/<feature>/plan-pr-body.md` with the script beside this file,
   passing your pull request attribution lines as the second argument:

       bash ${CLAUDE_PLUGIN_ROOT}/loop/feature-plan/plan-pr-body.sh <feature> "<pull request attribution lines>"

   It lives in its own file because loading a skill substitutes `$` followed by a digit in the
   skill's text, which broke the awk when the script was inline.

2. **Push and open.** Commit the body as `docs(<feature>): plan pr body`, push. If
   `gh pr view <feature>-plan --json number` finds a PR, use it. Otherwise
   `gh pr create --base <feature> --head <feature>-plan --title "docs(<feature>): plan,
   <n> tasks (#<issue>)" --body-file docs/tasks/<feature>/plan-pr-body.md`. Always pass
   `--base`.
3. Log `plan PR | router | plan PR #<n>`, commit, push. Stop: the PR URL, the task count, the
   largest scout estimate, and that merging it is the handoff to the loop.

**Updating** after feedback: steps 1 and 2 with `gh api -X PATCH repos/{owner}/{repo}/pulls/<n> -F
body=@docs/tasks/<feature>/plan-pr-body.md`, then a
`plan PR updated` row.

## The plan gate

On a `plan PR` row: `gh pr view <n> --json state -q .state`.

- **Merged.** Planning is done. Say so and end with `/feature-loop docs/tasks/<feature>` in a
  fenced block.
- **Open, with feedback from the owner.** A question only the owner can answer, or a change
  to a decision, is a reopened decision grill: log `readiness: owner questions` and run it
  here. Anything else: write their words to
  `docs/tasks/<feature>/feedback-<k>.md`, log a `feedback` row with it, dispatch the cutter in
  mode feedback, then a readiness round, then update the PR.
- **Open, nothing said.** Tell the owner it is waiting on them and stop.

## Resuming

A session may start with work in the tree that has no row. In the worktree:

    python3 ${CLAUDE_PLUGIN_ROOT}/loop/_lib/loop.py since 'plan row' --mine 'docs(<feature>): plan row'

- **A grill round commit after the last row.** The grill is in progress. Its file is the
  state. Resume the grill.
- **A `design` row is last.** Design is in progress and `design-log.md` is the state, in the
  tree or committed. If its last round has notes and no `Result:` line, the designer was cut off:
  dispatch that round again. Otherwise wait for the owner.
- **Uncommitted files from an agent step.** The router was cut off after dispatching. Run the
  step's check on what is there. Where it passes, keep the file. Where it fails or the file is
  missing, dispatch that agent again with
  `Previous attempt: interrupted. Its files are in the tree. Finish the job.` Then log the step
  with `, from resume` and route.
- **Nothing.** Route on the last row. Every step is safe to repeat: each agent rewrites the
  files its mode names.

## Stopping

A session stops in three places: the spec PR is open, the design is written up and its PR is
ready, or the plan PR is open. Say in one line what the owner does next, then give the next
command alone in a fenced block, because a fenced block gives the owner a copy button. After
the spec PR, and after the design PR:

    ```
    /feature-plan <feature>
    ```

After the plan PR it is `/feature-loop docs/tasks/<feature>`, which checks the merge itself.
Nothing follows the block.

## What you read, as router

- `plan-log.md`, and `git log` subjects when resuming
- the checks in "Routing on a result": headers, counts, one-line greps
- each agent's final message, which its definition keeps to a few lines
- the overview's Plan slices table, to dispatch the cutters

| Thought | Do this |
|---|---|
| "This readiness finding is a quick fix, I'll edit the task" | Dispatch the cutter. Your edit skips the next round's ruling. |
| "I'll read PLAN.md to check the cut" | The readiness reviewers check the tasks. You route on headers. |
| "The finding needs the owner, but I can guess" | `Owner: human` goes to the decision grill. Decisions have one home (G12). |
| "Round 3 is nearly clean, one more fix" | Three rounds, then the decision grill. A task still blocked after three fixes has a question in it. |
| "The size estimate is huge, I'll split the task" | Size never blocks in v1 (G14). It goes in the PR body for the owner. |
| "The owner said go, I'll merge the spec PR" | The owner merges. Merging is the approval. |
| "The owner liked this round, so the design is done" | Liking a round approves nothing. Wait for notes, or for them to ask for the write-up. |
| "I'll open the mockup to check the designer's work" | You read final messages. The owner looks at the mockup, and the critic does when asked. |
| "A critique would help before I show this" | The critic runs when the owner asks. Show the round. |
