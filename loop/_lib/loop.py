#!/usr/bin/env python3
"""Shell steps for /feature-plan, /feature-loop and their agents, one plain command each.

    python3 <plugin root>/loop/_lib/loop.py set-attribution --commit '<lines>' --pr '<lines>'
    python3 <plugin root>/loop/_lib/loop.py commit '<subject>' [<path>...] [--body '<text>'] [--allow-empty]
    python3 <plugin root>/loop/_lib/loop.py since '<subject pattern>' [--mine '<subject prefix>']
    python3 <plugin root>/loop/_lib/loop.py plan-gate <feature>
    python3 <plugin root>/loop/_lib/loop.py find-task <feature>
    python3 <plugin root>/loop/_lib/loop.py start <feature> <NN> <task branch>
    python3 <plugin root>/loop/_lib/loop.py row <run dir> <stage> <agent> '<result>' [--check <file>] [--file <name>] [--usage '<context> <tools> <min>'] [--with <path>...]
    python3 <plugin root>/loop/_lib/loop.py pr-body <feature> <NN>
    python3 <plugin root>/loop/_lib/loop.py pr-comment <feature> <NN> <task PR number>
    python3 <plugin root>/loop/_lib/loop.py cleanup <feature>
    python3 <plugin root>/loop/_lib/loop.py section <file>... -H '<heading>'... [--bare] [--subheads] [--preamble]
    python3 <plugin root>/loop/_lib/loop.py findings <file> [--status open,reopened] [--owner <o>] [--label <l>] [--titles | --count]
    python3 <plugin root>/loop/_lib/loop.py count <evidence file>
    python3 <plugin root>/loop/_lib/loop.py readiness-set <feature>
    python3 <plugin root>/loop/_lib/loop.py round-plan <run dir>
    python3 <plugin root>/loop/_lib/loop.py carry <run dir>
    python3 <plugin root>/loop/_lib/loop.py inert <base commit>
    python3 <plugin root>/loop/_lib/loop.py baseline <feature> <base commit>
    python3 <plugin root>/loop/_lib/loop.py run <name> [--grep '<regex>'] [--tail <n>] [--count] [--since <base commit>] -- <command>...
    python3 <plugin root>/loop/_lib/loop.py unit [<test file>...] [-t '<title regex>'] [--related]
    python3 <plugin root>/loop/_lib/loop.py port <start>
    python3 <plugin root>/loop/_lib/loop.py serve <port> [--stop]

Why a script. In a worktree-isolated session Claude Code refuses any Bash command that names
git in a form it cannot verify: a `;` chain, a loop, a `$(...)`, a variable, a heredoc next to
another command. It does not read script files, so the same git calls pass from here. And
loading a skill substitutes `$` followed by a digit in the skill's text with the skill's
arguments, which no file outside SKILL.md suffers.

<feature> is the feature's name or its directory, `docs/tasks/<feature>`. The feature branch
has the feature's name.

set-attribution stores the commit trailer and the pull request attribution lines, from the
session's own instructions, in this worktree's git dir and the repository's shared one. Run it
once per session, and again after switching to a new worktree. Nothing is committed.
commit stages the paths, if any, and commits them alone, or with no paths what is staged,
with the stored trailer, and
--body between the subject and the trailer. It fails when nothing is staged, so a commit whose
edit never landed cannot pass for one that did. --allow-empty commits with nothing staged, for a
recorded run that leaves the tree as it was.
since prints the commits after the last one whose subject contains the pattern, oldest first,
leaving out subjects that start with --mine, then `uncommitted:` and `git status --porcelain`.
plan-gate prints `no branch`, `no plan log`, `plan merged` or `plan not merged`.
find-task prints `<branch> <NN>` for each unmerged branch that adds a run log of this feature,
or `none`. It skips a branch with no history in common with the feature branch.
start cuts the task branch from HEAD, writes `runs/<NN>/log.md` with row 0 and commits it.
The skills, agents and scripts come from the plugin, so every agent runs the copy the session
loaded. Row 0's commit takes master's copy of each of the project's own loop files (TOOLING)
that differs from it, unless the feature branch changed that file itself since it forked.
row appends the next whole-numbered row to `<run dir>/log.md` and commits it, with any --with
paths, as `docs(<feature>): loop task <NN> row <#>`. --check first reads that file's header,
fails without writing a row when it is missing or invalid, and prints it to route on. It takes
a path from the repository root or, as --file does, a name in the run dir.
pr-body writes `runs/<NN>/pr-body.md` from the run files without anyone reading them. It
leaves out a `## For the PR` line whose every finding id is `fixed` in that file. A
task's pictures never reach a branch: it commits `runs/<NN>/shots` to
`refs/loop-shots/<feature>`, pushes that ref (once more when a push fails) and links the pictures at that commit. Each log
row whose Result starts `admitted ` is listed under its own heading, for the human to check.
pr-comment writes `pr-body.md` with its Before and after table swapped for a link to the task's
pull request, to a file outside the worktree, and prints its path.
cleanup removes every run file but each `log.md`, the task files, and the plan's drafts,
evaluation, PLAN.md, readiness and grill files, prunes the atlas, folds every `stats.md` total into `runs/stats.md`,
every finding that led to a fix into `runs/findings.md` and every `- ` line of a task's
`snags.md` into `runs/snags.md`, and stages it all. It commits nothing. It names every task with a
log but no stats total, so the feature's totals never come out short without saying so.
section prints the `## ` sections with these exact headings, each under its heading line, or
without it with --bare. --subheads keeps only their `### ` lines, --preamble adds what comes
before the first `## `. With several files each starts with a `==> <file> <==` line.
findings prints the ids of the findings with one of these statuses (open or reopened unless
--status says otherwise) and, with --owner, that Owner, and with --label, that label after the
id's dot; their `### ` lines with --titles; or how many there are with --count.
count prints an evidence file's count line, `<n> passed, <n> failed, ...` in the order of
OUTCOMES with every zero term left out, from the Outcome column of its Items table. It fails
when an outcome is none of them or the rows do not add up to `Items:`.
readiness-set prints the task files the next readiness round reviews: every task without a
READY readiness file, every task whose own file changed since the `Commit:` its readiness
file reviewed, and every task `--applies '<NN, NN>'` names (`all` for every task): the tasks
the cutter says its change reaches without editing them. A change to 00-overview.md or to a
neighbour sends no task back by itself.
round-plan tells a validation round what it may carry instead of running again. `gates:` is
`all`, `tsc lint` when only validation scripts changed since the last round, or `carried <k>`
when nothing outside docs and .claude did. `regression:` is `due`, or `carried <k>` when round
k ran the suite green and nothing outside docs, .claude and tests/validation has changed
since but files that round's diff from the base already held, or `skip (chore, inert)` for a
chore-only task whose `inert` lists nothing but deleted exports, read from the task file's
criteria and the base in the run dir's brief, or `scoped <spec>...` (`scoped none` when there
is none): the specs under tests/app the feature branch changed since it forked from master.
It is scoped only when tests/validation/README.md has a `## Shared files` section of
backticked globs (fnmatch, `*` crosses directories) and nothing in the task's diff matches
one. Otherwise it is `due`, the whole suite.
carry prints `carry <n>` when the latest validation passed at the current last code commit and
a round at that same code ran the regression suite green, so a final validation would only
repeat it. Comments on lines of their own changed since then (`// …`, or a `/* … */` or JSX
`{/* … */}` over one line or several) do not count as a change, so a review fix that only
rewrote comments carries.
A fix that changed only unit tests the unit gate runs (`*.test.*` or `*.spec.*` outside tests/)
prints `carry <n>, rerun lint tsc unit: …`: those gates are all it can move.
After a blocked validation it prints `report:` when nothing outside docs has changed since and
every blocking finding is now declined: the reporter can rule without a new run.
Otherwise it prints `validate:` and why.
inert lists every changed line under src since the base commit that is not a comment or blank,
folding a deleted `export` declaration into one `deleted export <name>` line, then a count.
baseline prints the unit and tsc gate lines of an evidence file whose Commit is the last code
commit at the base, which the previous task's validation already ran, or `run`. A `- jest:`
line, from a run that predates the unit gate, stands for the unit line.
run sends a command's output to a log file and prints only the lines matching --grep, the last
--tail of them, or their --count, then the exit code and the log's path. The log, as unit's,
goes under `<run dir>/logs`, which git ignores, for the run log the branch added last, or
else to the system temp folder. A run whose name starts with `regression`, `regression2` too,
also prints `- regression: <passed> passed of <total>` from Playwright's summary,
skipped tests left out and a test that passed on its retry counted as passed, for the evidence
to paste verbatim, with `, <n> flaky` after it when any did, and `; exit <code>` when the run
exited non-zero, which carry never counts as green.
With --since, as lint runs it, it also prints each warning in a file changed since that commit
as `<file>:<line> <message>`, then `- <name>: <n> warnings in files changed since <commit>`. Lint
exits 0 on warnings, so this line is how a warning in the task's own files fails the gate.
unit runs the unit tests, Jest or Vitest alike, and prints each failing file as `FAIL <file>`,
then `- unit: <failed> failed of <total> files` for the evidence, with `; exit <code>` after it
when the run exited non-zero, then the exit code and the log's path. With no files it runs
`pnpm test`. With files it runs only those, and only the tests whose titles match -t, and
prints each failing test as `✕ <title>` with the first lines of its error. --related runs the
tests that import the files instead. The runner comes from package.json: the `test` script's
`vp`, `vitest` or `jest`, or else a `vite-plus` or `vitest` dependency, or else Jest.
port prints the first port from <start>, stepping by 2, where nothing answers on it or on the
one above it, so a validator never waits on a server another checkout left running.
serve starts the project's `validation:server` script with VALIDATION_PORT=<port>, detached,
waits until it answers, and prints `serving <port>, log <path>`. It prints a `no
validation:server script` line and starts nothing when package.json has none. --stop stops it.
"""
import argparse
import contextlib
import fnmatch
import glob
import json
import os
import re
import signal
import socket
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ATLAS_PY = os.path.join(HERE, '..', 'feature-loop', 'atlas.py')
# The project's files the loop's agents run from the worktree. `start` syncs them from master.
# What planning leaves that nothing reads once the tasks are built. `cleanup` removes them.
PLAN_DRAFTS = ['plans', 'readiness', 'grill', 'EVALUATION.md', 'PLAN.md', 'plan-pr-body.md']
TOOLING = ['tests/validation/README.md', 'playwright.validation.config.ts']
NOT_CODE = [':!docs', ':!.claude']
OPEN = re.compile(r'^Status: (open|reopened)$')
FINDING = re.compile(r'^### (\S+) ')
FINDING_ID = re.compile(r'\b[VARU]\d+-\d+\b')


class Fail(Exception):
    pass


def run(*args, check=True):
    # Agents commit in one worktree at once, so another's index.lock is gone in a moment.
    for wait in (*[0.5] * 20, 0):
        p = subprocess.run(args, capture_output=True, text=True)
        if p.returncode == 0 or 'index.lock' not in p.stderr or not wait:
            break
        time.sleep(wait)
    if check and p.returncode != 0:
        raise Fail(f'{" ".join(args)} failed:\n{p.stderr.strip() or p.stdout.strip()}')
    return p


def git(*args, check=True):
    return run('git', *args, check=check).stdout.strip()


def feature_name(arg):
    return os.path.basename(os.path.normpath(arg))


def feature_dir(arg):
    return f'docs/tasks/{feature_name(arg)}'


def read(path):
    with open(path) as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'w') as f:
        f.write(text)


# Attribution

def attribution_dirs():
    own = git('rev-parse', '--absolute-git-dir')
    shared = os.path.abspath(git('rev-parse', '--git-common-dir'))
    return [os.path.join(d, 'claude-skills') for d in dict.fromkeys([own, shared])]


def attribution(kind):
    for d in attribution_dirs():
        path = os.path.join(d, kind)
        if os.path.exists(path):
            return read(path).strip()
    raise Fail(f'No {kind} attribution stored. Run `loop.py set-attribution` with the lines from your instructions.')


def cmd_set_attribution(a):
    for d in attribution_dirs():
        write(os.path.join(d, 'commit'), a.commit.strip() + '\n')
        write(os.path.join(d, 'pr'), a.pr.strip() + '\n')
    print('attribution stored')


# Commits

UNFILLED = re.compile(r'^\s*<<quote \S+>>\s*$', re.M)


def cmd_commit(a):
    trailer = attribution('commit')
    # Only these paths: the two reviews run at once, and one must not commit the other's file.
    only = ['--', *a.paths] if a.paths else []
    unfilled = [p for p in a.paths if '/runs/' in p and os.path.isfile(p) and UNFILLED.search(read(p))]
    if unfilled:
        raise Fail(f'{", ".join(unfilled)}: unfilled <<quote>> markers, so nothing was committed. '
                   'Run fill-quotes.py, fix what it lists, then commit.')
    if a.paths:
        git('add', '--', *a.paths)
    if not a.allow_empty and run('git', 'diff', '--cached', '--quiet', *only, check=False).returncode == 0:
        raise Fail('Nothing is staged, so nothing was committed. Pass --allow-empty to record a run with no change.')
    body = f'{a.body.strip()}\n\n' if a.body else ''
    git('commit', '-q', *(['--allow-empty'] if a.allow_empty else []), '-m', f'{a.subject}\n\n{body}{trailer}', *only)
    print(git('log', '-1', '--format=%h %s'))


def cmd_since(a):
    last = git('log', '-1', '--format=%H', '-F', f'--grep={a.pattern}')
    span = f'{last}..HEAD' if last else 'HEAD'
    for line in git('log', '--reverse', '--format=%h %s', span).splitlines():
        subject = line.split(' ', 1)[1] if ' ' in line else ''
        if not (a.mine and subject.startswith(a.mine)):
            print(line)
    print('uncommitted:')
    status = run('git', 'status', '--porcelain').stdout.rstrip('\n')
    if status:
        print(status)


# Where a feature stands

def cmd_plan_gate(a):
    name = feature_name(a.feature)
    if not git('ls-remote', '--heads', 'origin', name):
        print('no branch')
        return
    git('fetch', '-q', 'origin', name)
    log = f'origin/{name}:{feature_dir(name)}/plan-log.md'
    if run('git', 'cat-file', '-e', log, check=False).returncode != 0:
        print('no plan log')
        return
    rows = [l for l in git('show', log).splitlines() if '| plan PR |' in l]
    print('plan merged' if rows else 'plan not merged')


def cmd_find_task(a):
    name = feature_name(a.feature)
    runs = f'{feature_dir(name)}/runs/'
    git('fetch', '-q', 'origin')
    found = []
    for branch in git('branch', '--format=%(refname:short)', '--no-merged', f'origin/{name}').splitlines():
        # A branch with unrelated history has no merge base, so the three-dot diff below would fail.
        if run('git', 'merge-base', f'origin/{name}', branch, check=False).returncode:
            continue
        changed = git('diff', '--name-only', f'origin/{name}...{branch}', '--', runs).splitlines()
        logs = [p for p in changed if p.endswith('/log.md')]
        if not logs:
            continue
        state = run('gh', 'pr', 'view', branch, '--json', 'state', '-q', '.state', check=False)
        if state.stdout.strip() == 'MERGED':
            continue
        found.append(f'{branch} {logs[0][len(runs):].split("/")[0]}')
    print('\n'.join(found) if found else 'none')


def sync_tooling():
    """Stage master's copy of each tooling path the feature has not changed itself. Returns a note."""
    git('fetch', '-q', 'origin', 'master')
    fork = git('merge-base', 'origin/master', 'HEAD')
    def differs(ref, p):
        return run('git', 'diff', '--quiet', ref, 'HEAD', '--', p, check=False).returncode != 0
    # Master's copy of a path the feature changed would revert the feature's change (issue #47).
    own = [p for p in TOOLING if differs(fork, p)]
    stale = [p for p in TOOLING if p not in own and differs('origin/master', p)]
    if stale:
        # Remove, then take master's: a file master deleted must not survive in a directory.
        git('rm', '-r', '-q', '--ignore-unmatch', '--', *stale)
        kept = [p for p in stale
                if run('git', 'cat-file', '-e', f'origin/master:{p}', check=False).returncode == 0]
        if kept:
            git('checkout', 'origin/master', '--', *kept)
    note = 'loop tooling synced from master' if stale else 'loop tooling matches master'
    return note + (f', feature\'s own {", ".join(own)} kept' if own else '')


def cmd_start(a):
    trailer = attribution('commit')
    name, d = feature_name(a.feature), feature_dir(a.feature)
    log = f'{d}/runs/{a.task}/log.md'
    if os.path.exists(log):
        raise Fail(f'{log} already exists.')
    git('checkout', '-q', '-b', a.branch)
    base = git('rev-parse', '--short', 'HEAD')
    try:
        note = sync_tooling()
    except Fail:
        git('reset', '-q', '--hard', 'HEAD')
        git('checkout', '-q', '-')
        git('branch', '-q', '-D', a.branch)
        raise
    write(log, f'# Run log: task {a.task}\nTask branch: {a.branch}\nBase commit: {base}\n\n'
               '| # | Stage | Agent | Code commit | Result | File | Context | Tools | Min |\n'
               '|---|---|---|---|---|---|---|---|---|\n'
               f'| 0 | start | orchestrator | {base} | task branch created, {note} | log.md | | | |\n')
    git('add', '--', log)
    git('commit', '-q', '-m', f'docs({name}): loop task {a.task} row 0\n\n{trailer}')
    print(git('log', '-1', '--format=%h %s'))


REPORTS = {'Validation', 'Architecture', 'Review', 'Feedback'}
HEADERS = {'Survey': ['Base', 'Anchors'], 'Evidence': ['Commit', 'Items'],
           'Brief': ['Task file', 'Base', 'Counts', 'PR title'],
           **{k: ['Commit', 'Verdict', 'Blocking', 'Disputed', 'Repeat'] for k in REPORTS}}


def header(path):
    """The header lines of a handoff file, or Fail saying what is wrong with them."""
    if not os.path.exists(path):
        raise Fail(f'{path} does not exist.')
    lines = read(path).splitlines()
    kind = lines[0][2:].split(' ')[0].rstrip(':') if lines and lines[0].startswith('# ') else ''
    keys = HEADERS.get(kind)
    if not keys:
        raise Fail(f'{path} does not open with a handoff header.')
    head = lines[:len(keys) + 1]
    if [l.split(':')[0] for l in head[1:]] != keys:
        raise Fail(f'{path} header is not {", ".join(keys)}, in that order.')
    if kind in REPORTS:
        verdict, blocking = (l.split(':', 1)[1].strip() for l in head[2:4])
        if (verdict in ('PASS', 'APPROVED', 'CLEAN')) != (blocking == '0'):
            raise Fail(f'{path} says {verdict} with Blocking {blocking}.')
        found = sum(fields.get('Status') in ('open', 'reopened') for _, fields in findings(path))
        if str(found) != blocking:
            raise Fail(f'{path} says Blocking {blocking} and has {found} open or reopened findings.')
    return head


def cmd_row(a):
    trailer = attribution('commit')
    check = a.check and (a.check if os.path.exists(a.check) else os.path.join(a.run_dir, a.check))
    head = header(check) if check else []
    log = f'{a.run_dir}/log.md'
    d = os.path.normpath(a.run_dir).split(os.sep)
    numbers = re.findall(r'^\| (\d+) \|', read(log), re.M)
    n = int(numbers[-1]) + 1
    code = git('log', '-1', '--format=%h', '--', '.', ':!docs/tasks', ':!tests/validation')
    cells = [n, a.stage, a.agent, code, a.result, a.file or '', *(a.usage.split() + ['', '', ''])[:3]]
    before = read(log)
    write(log, before + '|' + '|'.join(f' {str(c).replace("|", "/")} ' if c != '' else ' ' for c in cells) + '|\n')
    paths = [log, *a.paths]
    try:
        git('add', '--', *paths)
        git('commit', '-q', '-m', f'docs({d[-3]}): loop task {d[-1]} row {n}\n\n{trailer}', '--', *paths)
    except Fail:
        # No row without its commit, so the caller can run `row` again.
        write(log, before)
        run('git', 'reset', '-q', '--', log, check=False)
        raise
    print('\n'.join([*head, git('log', '-1', '--format=%h %s')]))


# The pull request and the cleanup

def sections(text, headings, bare):
    out, keep = [], False
    for line in text.splitlines():
        if line.startswith('## '):
            keep = line[3:].strip() in headings
            if keep and not bare:
                out.append(line)
            continue
        if keep:
            out.append(line)
    return '\n'.join(out)


def for_the_pr(path):
    """The file's `## For the PR` lines, without those whose every finding id is fixed there:
    a review runs once, so no later round drops them (issue #61)."""
    if not os.path.exists(path):
        return ''
    fixed = {m.group(1) for h, fields in findings(path)
             if fields.get('Status') == 'fixed' and (m := FINDING.match(h))}
    return '\n'.join(l for l in sections(read(path), {'For the PR'}, bare=True).splitlines()
                     if not ((ids := FINDING_ID.findall(l)) and set(ids) <= fixed))


def latest(d, stem):
    found = [(int(m.group(1)), p) for p in glob.glob(f'{d}/{stem}-*.md')
             if (m := re.search(rf'{stem}-(\d+)\.md$', p))]
    return max(found)[1] if found else None


def findings(path):
    """Each `### ` finding in the file, as (heading line, {field: value})."""
    out = []
    for line in read(path).splitlines():
        if line.startswith('### '):
            out.append((line, {}))
        elif line.startswith('## '):
            out.append((None, {}))
        elif out and out[-1][0] and (m := re.match(r'^([A-Z][\w ]*): (.*)$', line)):
            out[-1][1].setdefault(m.group(1), m.group(2).strip())
    return [f for f in out if f[0]]


def matching(paths, status):
    return [h for p in paths if p and os.path.exists(p)
            for h, fields in findings(p) if fields.get('Status') == status]


def push_shots(name, d):
    """Commit the pictures in <d> to refs/loop-shots/<feature>, which no clone or fetch
    downloads and no branch ever merges, push it, and return the commit the PR links."""
    ref = f'refs/loop-shots/{name}'
    with tempfile.TemporaryDirectory() as tmp:
        env = {**os.environ, 'GIT_INDEX_FILE': os.path.join(tmp, 'index')}
        subprocess.run(['git', 'add', '-f', '--', d], env=env, check=True, capture_output=True)
        tree = subprocess.run(['git', 'write-tree'], env=env, check=True, capture_output=True,
                              text=True).stdout.strip()
    run('git', 'fetch', '-q', 'origin', f'+{ref}:{ref}', check=False)
    parent = run('git', 'rev-parse', '-q', '--verify', ref, check=False).stdout.strip()
    if parent and git('rev-parse', f'{parent}^{{tree}}') == tree:
        return parent
    sha = git('commit-tree', tree, *(['-p', parent] if parent else []), '-m', f'shots: {d}')
    git('update-ref', ref, sha)
    try:
        git('push', '-q', 'origin', f'{sha}:{ref}')
    except Fail:
        # A remote disconnect has failed this push where a plain rerun passed.
        git('push', '-q', 'origin', f'{sha}:{ref}')
    return sha


def cmd_pr_body(a):
    name, f = feature_name(a.feature), feature_dir(a.feature)
    d = f'{f}/runs/{a.task}'
    task_file = next(iter(sorted(glob.glob(f'{f}/{a.task}-*.md'))), f'{f}/{a.task}-*.md')
    validation, architecture = latest(d, 'validation'), latest(d, 'architecture')
    if not validation:
        raise Fail(f'No validation file in {d}.')
    feedback = sorted(glob.glob(f'{d}/feedback-*.md'))
    out = [f'Task {a.task} of `{name}`: `{task_file}`. Every handoff file is in `{d}/`.',
           '', for_the_pr(f'{d}/brief.md'),
           '', '## Validation', for_the_pr(validation)]
    shots = f'{d}/shots/shots.md'
    if os.path.exists(shots):
        sha = push_shots(name, f'{d}/shots')
        repo = run('gh', 'repo', 'view', '--json', 'nameWithOwner', '-q', '.nameWithOwner').stdout.strip()
        url = f'https://github.com/{repo}/blob/{sha}/{d}/shots'
        rows = [re.sub(r'\]\((before|after|diff)/([^)]*)\)', lambda m: f']({url}/{m.group(1)}/{m.group(2)}?raw=true)', l)
                for l in read(shots).splitlines() if l.startswith('|')]
        out += ['', '## Before and after', *rows]
    out += ['', '## Design review',
            for_the_pr(architecture) if architecture else 'Skipped: style or chore only.',
            '', '## Code review', for_the_pr(f'{d}/review-1.md')]
    for fb in feedback:
        out += ['', '## Your feedback', for_the_pr(fb)]
    log = read(f'{d}/log.md') if os.path.exists(f'{d}/log.md') else ''
    admitted = [f'- Row {m.group(1)}: {m.group(2)}'
                for m in re.finditer(r'^\| (\d+) \|[^|]*\|[^|]*\|[^|]*\| (admitted [^|]*?) \|', log, re.M)]
    if admitted:
        out += ['', '## Admitted without you, for you to check', *admitted]
    disputed = (matching([validation, architecture], 'disputed')
                + matching([f'{d}/review-1.md', *feedback], 'declined'))
    out += ['', '## Disputed, for you to settle', *(disputed or ['None.']),
            '', attribution('pr')]
    write(f'{d}/pr-body.md', '\n'.join(out) + '\n')
    print(f'{d}/pr-body.md: {len(disputed)} disputed')


def cmd_pr_comment(a):
    body = read(f'{feature_dir(a.feature)}/runs/{a.task}/pr-body.md')
    body = re.sub(r'(## Before and after\n)(\|.*\n)*', rf"\g<1>On #{a.number}, the task's pull request.\n", body)
    path = os.path.join(tempfile.mkdtemp(prefix='pr-comment-'), 'pr-comment.md')
    write(path, body)
    print(path)


def rows(path):
    """The table rows an earlier cleanup folded into <path>, so a second run keeps them."""
    return ([l for l in read(path).splitlines() if l.startswith('| ') and not l.startswith('| Task')]
            if os.path.exists(path) else [])


def cmd_cleanup(a):
    name, f = feature_name(a.feature), feature_dir(a.feature)
    kept = (f'{f}/runs/stats.md', f'{f}/runs/findings.md', f'{f}/runs/snags.md')
    totals = [read(s).rstrip('\n').splitlines()[-1] for s in sorted(glob.glob(f'{f}/runs/*/stats.md'))
              if read(s).strip()]
    folded = {t.split('|')[1].strip() for t in totals if t.startswith('|')}
    missing = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(f'{f}/runs/*/log.md')
                     if os.path.basename(os.path.dirname(p)) not in folded)
    # Every finding that led to a fix, one line each: what the gates changed, for tuning the loop.
    fixed = [f'| {os.path.basename(d.rstrip("/"))} | {h[4:]} | {fields["Fix"]} |'
             for d in sorted(glob.glob(f'{f}/runs/*/'))
             for p in dict.fromkeys([latest(d, 'validation'), latest(d, 'architecture'), f'{d}review-1.md',
                                     *sorted(glob.glob(f'{d}feedback-*.md'))])
             if p and os.path.exists(p)
             for h, fields in findings(p) if fields.get('Fix') and not fields['Fix'].startswith('Declined')]
    # A feedback round after a cleanup restores a task's run files, so a later cleanup meets
    # that task again: its new total replaces the old one, and a finding is kept once.
    totals = list({t.split('|')[1].strip() if '|' in t else t: t for t in rows(kept[0]) + totals}.values())
    fixed = list(dict.fromkeys(rows(kept[1]) + fixed))
    # What cost each task a retry or a round without being about its code, for tuning the loop.
    snags = [f'| {os.path.basename(os.path.dirname(p))} | {l[2:].strip()} |'
             for p in sorted(glob.glob(f'{f}/runs/*/snags.md'))
             for l in read(p).splitlines() if l.startswith('- ')]
    snags = list(dict.fromkeys(rows(kept[2]) + snags))
    doomed = [p for p in git('ls-files', '--', f'{f}/runs').splitlines()
              if not p.endswith('/log.md') and p not in kept]
    doomed += git('ls-files', '--', *(f'{f}/{p}' for p in PLAN_DRAFTS)).splitlines()
    doomed += [p for p in git('ls-files', '--', f'{f}/*.md').splitlines() if TASK.match(os.path.basename(p))]
    if doomed:
        git('rm', '-q', '--', *doomed)
    run(sys.executable, ATLAS_PY, 'prune', 'HEAD', '--stale')
    if os.path.exists('docs/tasks/atlas.md'):
        git('add', '--', 'docs/tasks/atlas.md')
    if totals:
        write(f'{f}/runs/stats.md', '\n'.join([
            f'# {name}: task sizes', '',
            "Each task's total from its `runs/<NN>/stats.md`, kept when the run files were removed.",
            "Each task's full record of rows is its `runs/<NN>/log.md`.", '',
            '| Task | Runs | Largest context | Total context | Over 50k | Active min | Wall min |',
            '|---|---|---|---|---|---|---|', *totals]) + '\n')
        git('add', '--', f'{f}/runs/stats.md')
    if fixed:
        write(f'{f}/runs/findings.md', '\n'.join([
            f'# {name}: findings that were fixed', '', '| Task | Finding | Fix |', '|---|---|---|', *fixed]) + '\n')
        git('add', '--', f'{f}/runs/findings.md')
    if snags:
        write(f'{f}/runs/snags.md', '\n'.join([
            f'# {name}: snags', '', '| Task | Snag |', '|---|---|', *snags]) + '\n')
        git('add', '--', f'{f}/runs/snags.md')
    print(f'removed {len(doomed)} run and plan files, folded {len(totals)} stats totals, kept {len(fixed)} fixed findings, {len(snags)} snags')
    if missing:
        print(f'no stats total for task {", ".join(missing)}: fold it in by hand from run-stats.py')


# Reading for agents

def cmd_section(a):
    if not a.heading and not a.preamble:
        raise Fail('section needs -H <heading> or --preamble.')
    many = len(a.files) > 1
    for path in a.files:
        text = read(path)
        out = []
        if a.preamble:
            out.append(text.split('\n## ', 1)[0].rstrip('\n'))
        if a.heading:
            body = sections(text, set(a.heading), a.bare)
            if not body.strip() and not many:
                raise Fail(f'No section {", ".join(a.heading)} in {path}.')
            if a.subheads:
                body = '\n'.join(l for l in body.splitlines() if l.startswith('### '))
            out.append(body)
        if many:
            print(f'==> {path} <==')
        print('\n'.join(out))


def label(heading):
    """`tooling` from `### V3-1 · tooling`."""
    return heading.split('·', 1)[1].strip() if '·' in heading else ''


def cmd_findings(a):
    statuses = set(a.status.split(','))
    hits = [(h, fields) for h, fields in findings(a.file)
            if fields.get('Status') in statuses and (not a.owner or fields.get('Owner') == a.owner)
            and (not a.label or label(h) == a.label)]
    if a.count:
        print(len(hits))
        return
    for h, _ in hits:
        m = FINDING.match(h)
        print(h if a.titles else (m.group(1) if m else h))


OUTCOMES = ['passed', 'failed', 'blocked', 'carried', 'photographed', 'manual', 'not run']


def cmd_count(a):
    rows = [l for l in sections(read(a.file), {'Items'}, bare=True).splitlines() if l.startswith('|')][2:]
    # The Outcome cell. A `|` inside a command is written `\|`.
    outcomes = [re.split(r'(?<!\\)\|', r)[4].strip() for r in rows]
    if odd := [o for o in outcomes if o not in OUTCOMES]:
        raise Fail(f'{a.file}: an outcome that is none of {", ".join(OUTCOMES)}: {odd[0]}')
    items = re.search(r'^Items: (\d+)', read(a.file), re.M)
    if not items or int(items.group(1)) != len(rows):
        raise Fail(f'{a.file} says Items: {items and items.group(1)} and has {len(rows)} rows in Items.')
    print(', '.join(f'{outcomes.count(o)} {o}' for o in OUTCOMES if o in outcomes))


# Which tasks a readiness round reviews

TASK = re.compile(r'^(?!00-)(\d\d[a-z]?)-.*\.md$')


def cmd_readiness_set(a):
    d = feature_dir(a.feature)
    tasks = {m.group(1): f'{d}/{f}' for f in sorted(os.listdir(d)) if (m := TASK.match(f))}
    # The cutter's `Applies to:` line: the tasks a change reaches without editing their file.
    applies = set(tasks) if a.applies.strip() == 'all' else set(re.findall(r'\d\d[a-z]?', a.applies))
    if applies - set(tasks):
        raise Fail(f'--applies names no task file: {", ".join(sorted(applies - set(tasks)))}.')
    for nn, path in tasks.items():
        ready = f'{d}/readiness/{nn}.md'
        head = read(ready).splitlines()[:6] if os.path.exists(ready) else []
        commit = next((l.split(': ', 1)[1] for l in head if l.startswith('Commit: ')), '')
        diff = run('git', 'diff', '--name-only', commit, '--', path, check=False)
        if ('Verdict: READY' not in head or not commit or diff.returncode or diff.stdout.strip()
                or nn in applies):
            print(path)


# What a validation round can carry

def rounds(run_dir, stem):
    """[(n, path)] of <stem>-<n>.md in the run dir, oldest first."""
    return sorted((int(m.group(1)), p) for p in glob.glob(f'{run_dir}/{stem}-*.md')
                  if (m := re.search(rf'{stem}-(\d+)\.md$', p)))


def committed_at(path):
    """The commit that last wrote <path>: the tree that round checked."""
    return git('log', '-1', '--format=%H', '--', path)


def changed(since, *exclude):
    return git('diff', '--name-only', since, 'HEAD', '--', '.', *NOT_CODE, *exclude).splitlines()


# A chore task with an inert diff runs only the tests/app specs it touches, and that counts.
REGRESSION = re.compile(r'^- regression: (?:not run, chore with inert diff; )?(\d+) passed of (\d+)(?!\d|.*; exit)', re.M)


def green_regression(run_dir):
    """(round, commit) of the latest evidence whose regression run was green."""
    for n, path in reversed(rounds(run_dir, 'evidence')):
        m = REGRESSION.search(read(path))
        if m and m.group(1) == m.group(2):
            return n, committed_at(path)
    return None


def cmd_round_plan(a):
    evidence = rounds(a.run_dir, 'evidence')
    if not evidence:
        print('gates: all')
    else:
        n, path = evidence[-1]
        files = changed(committed_at(path))
        print('gates: ' + (f'carried {n}' if not files
                           else 'tsc lint' if all(f.startswith('tests/validation/') for f in files)
                           else 'all'))
    green = green_regression(a.run_dir)
    base = task_base(a.run_dir)
    scope = regression_scope(base)
    print(f'regression: carried {green[0]}' if green and inside_diff(green[1], base)
          else 'regression: skip (chore, inert)' if chore_inert(a.run_dir)
          else 'regression: due' if scope is None
          else f'regression: scoped {" ".join(scope) or "none"}')


def task_base(run_dir):
    brief = f'{run_dir}/brief.md'
    m = os.path.exists(brief) and re.search(r'^Base: .* @ (\S+)', read(brief), re.M)
    return m and m.group(1)


def inside_diff(since, base):
    """True when every code file changed since <since> was already in base..<since>."""
    after = set(changed(since, ':!tests/validation'))
    return not after or bool(base) and after <= set(
        git('diff', '--name-only', base, since, '--', '.', *NOT_CODE).splitlines())


SHARED = 'tests/validation/README.md'


def regression_scope(base):
    """The tests/app specs the feature changed, or None for the whole suite."""
    shared = re.findall(r'`([^`]+)`', sections(read(SHARED), ['Shared files'], True)) if os.path.exists(SHARED) else []
    fork = git('merge-base', 'origin/master', 'HEAD', check=False)
    if not base or not shared or not fork or any(
            fnmatch.fnmatch(f, g) for f in changed(base) for g in shared):
        return None
    return [f for f in git('diff', '--name-only', fork, 'HEAD', '--', 'tests/app').splitlines()
            if re.search(r'\.spec\.[jt]sx?$', f) and os.path.exists(f)]


def chore_inert(run_dir):
    """True for a chore-only task whose diff under src is comments and deleted exports."""
    run_dir = os.path.normpath(run_dir)
    task = sorted(glob.glob(f'{os.path.dirname(os.path.dirname(run_dir))}/{os.path.basename(run_dir)}-*.md'))
    brief = f'{run_dir}/brief.md'
    base = os.path.exists(brief) and re.search(r'^Base: .* @ (\S+)', read(brief), re.M)
    if not task or not base:
        return False
    kinds = re.findall(r'^\d+\. \[(\w+)\]', read(task[0]), re.M)
    return (bool(kinds) and set(kinds) == {'chore'}
            and all(o.split(': ', 1)[-1].startswith('deleted export ') for o in inert(base.group(1))[0]))


def cmd_carry(a):
    validations = rounds(a.run_dir, 'validation')
    if not validations:
        print('validate: no validation yet')
        return
    n, path = validations[-1]
    header = read(path).splitlines()[:6]
    commit = next((l.split(':', 1)[1].strip() for l in header if l.startswith('Commit:')), '')
    green = green_regression(a.run_dir)
    code = run('git', 'diff', '--quiet', commit, 'HEAD', '--', '.', ':!docs/tasks', ':!tests/validation',
               check=False).returncode != 0
    tests = code_changed(commit, ':!docs/tasks', ':!tests/validation')
    if 'Verdict: PASS' not in header:
        statuses = [fields.get('Status') for _, fields in findings(path)]
        ran = rounds(a.run_dir, 'evidence')
        declined = ('declined' in statuses and not {'open', 'reopened'} & set(statuses)
                    and ran and not changed(committed_at(ran[-1][1])))
        print(f'report: validation {n} is blocked and the fix only declined' if declined
              else f'validate: validation {n} did not pass')
    elif not all(UNIT_TEST.match(f) for f in tests):
        print(f'validate: code changed since validation {n} at {commit}')
    elif not green or not all(UNIT_TEST.match(f) for f in code_changed(green[1], ':!tests/validation')):
        print(f'validate: no green regression run at {commit}')
    elif tests:
        print(f'carry {n}, rerun lint tsc unit: only test files changed since')
    else:
        print(f'carry {n}' + (', only comment lines changed since' if code else ''))


# A stripped line that is one comment: `// …`, or a `/* … */` or JSX `{/* … */}` that opens and
# closes on it.
LINE_COMMENT = re.compile(r'^(//.*|/\*((?!\*/).)*\*/|\{/\*((?!\*/).)*\*/\})$')
DIRECTIVE = re.compile(r'@ts-|eslint|prettier|istanbul|jest-|vitest-')


# A unit test the unit gate runs: `*.test.ts(x)` or `*.spec.ts(x)` outside tests/, which holds
# the Playwright specs.
UNIT_TEST = re.compile(r'^(?!tests/).*\.(test|spec)\.[jt]sx?$')


def code_lines(text):
    """The file's lines without the blank ones and the comments on lines of their own. A
    directive is code, and so is a line with code beside its comment."""
    # shortcut: a comment-shaped line inside a template literal or JSX text counts as a comment; parse the file if that ever bites.
    out, tail = [], None
    for line in text.splitlines():
        s = line.strip()
        if tail is not None:
            # Inside a block comment: `tail` is what may follow its `*/`, `}` for a JSX one.
            end = s.find('*/')
            comment = end < 0 or s[end + 2:] == tail
            if end >= 0:
                tail = None
        elif s.startswith(('/*', '{/*')) and '*/' not in s:
            # Only a block that opens its line: `/*` after code may sit in a string, as in a glob.
            comment, tail = True, '}' if s[0] == '{' else ''
        else:
            comment = not s or LINE_COMMENT.match(s)
        if not comment or DIRECTIVE.search(s):
            out.append(line)
    return out


def blob(sha):
    return subprocess.run(['git', 'cat-file', '-p', sha], capture_output=True).stdout.decode(errors='replace')


def code_changed(since, *exclude):
    """The files outside docs changed since <since> by more than comments and blank lines."""
    files = set()
    for l in git('diff', '--raw', since, 'HEAD', '--', '.', *NOT_CODE, *exclude).splitlines():
        (old_mode, new_mode, old, new, status), paths = l[1:].split('\t')[0].split(), l.split('\t')[1:]
        if status != 'M' or old_mode != new_mode or code_lines(blob(old)) != code_lines(blob(new)):
            files.add(paths[-1])
    return files


COMMENT = re.compile(r'^\s*(//|/\*|\*|\{/\*|$)')
EXPORT = re.compile(r'^\s*export (?:const|let|var|function|type|interface|enum|class) (\w+)')
# A deleted statement goes on past a line with open brackets, a line that ends in an operator,
# or a line followed by one that starts with an operator.
CONTINUES = re.compile(r'(=>|[=,|&(\[{:?])\s*$')
LEADS = re.compile(r'-\s*[|&.?:]')


def brackets(text):
    return sum(map(text.count, '([{')) - sum(map(text.count, ')]}'))


def inert(base):
    """([change], comment count) of the lines under src changed since <base>."""
    others, comments, file = [], 0, ''
    lines = git('diff', '-U0', base, 'HEAD', '--', 'src').splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        i += 1
        if line.startswith('diff --git '):
            # Not the `+++ ` line, which is /dev/null for a deleted file.
            file = line.split(' b/', 1)[-1]
            continue
        if line.startswith(('--- ', '+++ ')) or line[:1] not in ('+', '-'):
            continue
        sign, text = line[0], line[1:]
        if COMMENT.match(text):
            comments += 1
            continue
        if sign == '-' and (m := EXPORT.match(text)):
            # The rest of the deleted statement: the removed lines up to the one that ends it.
            depth = brackets(text)
            while (i < len(lines) and lines[i].startswith('-') and not lines[i].startswith('--- ')
                   and (depth > 0 or CONTINUES.search(text) or LEADS.match(lines[i]))):
                text = lines[i][1:]
                depth += brackets(text)
                i += 1
            others.append(f'{file}: deleted export {m.group(1)}')
            continue
        others.append(f'{file}: {sign} {text.strip()[:160]}')
    return others, comments


def cmd_inert(a):
    others, comments = inert(a.base)
    for o in others:
        print(o)
    print(f'inert: {comments} comment lines, {len(others)} other changes')


def cmd_baseline(a):
    code = git('log', '-1', '--format=%H', a.base, '--', '.', ':!docs/tasks', ':!tests/validation')
    found = {}
    for path in glob.glob(f'{feature_dir(a.feature)}/runs/*/evidence-*.md'):
        text = read(path)
        m = re.search(r'^Commit: (\S+)', text, re.M)
        at = m and run('git', 'rev-parse', '-q', '--verify', f'{m.group(1)}^{{commit}}', check=False).stdout.strip()
        if code and at == code:
            for line in text.splitlines():
                if (g := re.match(r'- (unit|jest|tsc): ', line)) and 'carried' not in line:
                    found.setdefault('tsc' if g.group(1) == 'tsc' else 'unit', line)
    print(f"{found['unit']}\n{found['tsc']}" if len(found) == 2 else 'run')


def run_logs():
    """`<run dir>/logs`, which git ignores, for the run log this branch added last, or None,
    the system temp folder, which is cleaned before the reporter or an audit reads the logs."""
    log = git('log', '-1', '--diff-filter=A', '--format=', '--name-only', '--',
              'docs/tasks/*/runs/*/log.md', check=False).split('\n')[0]
    if not log:
        return None
    d = os.path.abspath(os.path.join(os.path.dirname(log), 'logs'))
    write(os.path.join(d, '.gitignore'), '*\n')
    return d


def logged(name, cmd):
    """Run cmd with its output to <logs>/run-*/<name>.log: (exit code, log path)."""
    path = os.path.join(tempfile.mkdtemp(prefix='run-', dir=run_logs()), f'{name}.log')
    with open(path, 'w') as f:
        # No stdin, so a bare `vitest` runs once instead of watching.
        code = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT).returncode
    return code, path


def cmd_run(a):
    if not a.cmd:
        raise Fail('run needs a command after --.')
    code, path = logged(a.name, a.cmd)
    lines = read(path).splitlines()
    if a.grep:
        lines = [l for l in lines if re.search(a.grep, l)]
    if a.count:
        print(len(lines))
    else:
        for l in lines[-a.tail:] if a.tail else lines:
            print(l)
    if a.name.startswith('regression'):
        # Playwright's closing summary: `  116 passed (4.1m)`, `  2 failed`, `  1 flaky`, ...
        # The line reporter puts cursor codes (ESC[1A ESC[2K) before `1 failed`, so strip every CSI.
        counts = {m.group(2): int(m.group(1)) for l in read(path).splitlines()
                  if (m := re.match(r'^\s*(\d+) (passed|failed|flaky|interrupted|did not run)\b',
                                    re.sub(r'\x1b\[[0-9;?]*[A-Za-z]', '', l)))}
        if counts:
            # A non-zero exit is never green, whatever the counts say.
            failed = f'; exit {code}' if code else ''
            # A flaky test passed on its retry: it counts as passed, and is named.
            flaky = f', {counts["flaky"]} flaky' if counts.get('flaky') else ''
            print(f'- regression: {counts.get("passed", 0) + counts.get("flaky", 0)} passed of '
                  f'{sum(counts.values())}{flaky}{failed}')
    if a.since:
        found = lint_warnings(read(path), set(git('diff', '--name-only', a.since).splitlines()))
        for w in found:
            print(w)
        print(f'- {a.name}: {len(found)} warnings in files changed since {a.since}')
    print(f'exit {code}, log {path}')


# shortcut: ESLint's default stylish output only (eslint, next lint), a file line then its
# `12:5  warning ...` lines; add a pattern if a project's linter prints another format.
LINT_WARNING = re.compile(r'^\s*(\d+):\d+\s+warning\b:?\s*(.*)', re.I)


def lint_warnings(log, changed):
    """`<file>:<line> <message>` for each warning lint printed in one of the changed files."""
    found, file = [], None
    for l in log.splitlines():
        l = re.sub(r'\x1b\[[0-9;?]*[A-Za-z]', '', l)
        if l.strip() and not l[0].isspace() and not LINT_WARNING.match(l):
            name = l.strip()
            file = os.path.normpath(os.path.relpath(name) if os.path.isabs(name) else name)
        elif file in changed and (m := LINT_WARNING.match(l)):
            found.append(f'{file}:{m.group(1)} {m.group(2).strip()}')
    return found


def unit_runner(root='.'):
    """The project's unit test runner, `vp`, `vitest` or `jest`, from its package.json."""
    try:
        pkg = json.loads(read(os.path.join(root, 'package.json')))
    except (OSError, ValueError):
        pkg = {}
    if m := re.search(r'\b(vp|vitest|jest)\b', pkg.get('scripts', {}).get('test', '')):
        return m.group(1)
    deps = {**pkg.get('dependencies', {}), **pkg.get('devDependencies', {})}
    return 'vp' if 'vite-plus' in deps else 'vitest' if 'vitest' in deps else 'jest'


# `run` so Vitest never starts watching.
UNIT_FILES = {'jest': ['jest'], 'vitest': ['vitest', 'run'], 'vp': ['vp', 'test', 'run']}
UNIT_RELATED = {'jest': ['jest', '--findRelatedTests'], 'vitest': ['vitest', 'related', '--run'],
                'vp': ['vp', 'test', 'related']}


def unit_cmd(files=(), title=None, related=False, root='.'):
    """The command that runs these unit test files, or the tests related to them, or all."""
    if not files:
        return ['pnpm', 'test']
    runner = unit_runner(root)
    return (['pnpm', 'exec', *(UNIT_RELATED if related else UNIT_FILES)[runner], *files]
            + (['-t', title] if title else []))


# Jest prints `FAIL <file>` and `  ● <title>`; Vitest ` FAIL  <file> > <title>`, or
# ` FAIL  <file> [ <file> ]` when the file fails to load. Either may put a project's name,
# `server` or `|server|`, before the file.
FAILED = re.compile(r'^ ?FAIL\s+(?:[^\s/.]+\s+)?(\S+)( > .+| \[ .+)?')
JEST_TEST = re.compile(r'^\s+● (?!Console)(.+)')
# What ends a failure's message: its source excerpt, its stack, a separator or the next result.
MESSAGE_END = re.compile(r'^\s*(>?\s*\d+\s*\||at |❯ |⎯)|^ ?(PASS|FAIL) |^\s*(Test Suites:|Test Files )')
# Jest: `Test Suites: 2 failed, 1 passed, 3 total`. Vitest: ` Test Files  2 failed | 1 passed (3)`.
FILES_SUMMARY = re.compile(r'^\s*(Test Suites:|Test Files ).*?(\d+) total|^\s*Test Files .*\((\d+)\)')


def cmd_unit(a):
    if a.related and not a.files:
        raise Fail('unit --related needs the files whose tests to run.')
    code, path = logged('unit', unit_cmd(a.files, a.title, a.related))
    lines = [re.sub(r'\x1b\[[0-9;?]*[A-Za-z]', '', l) for l in read(path).splitlines()]
    files, details, take, summary = [], [], 0, None
    for l in lines:
        failed, test = FAILED.match(l), JEST_TEST.match(l)
        if failed and failed.group(1) not in files:
            files.append(failed.group(1))
        if (failed and failed.group(2)) or test:
            heading = f'✕ {test.group(1) if test else l.split("FAIL", 1)[1].strip()}'
            # Jest repeats every failure under `Summary of all failing tests`.
            take = 0 if heading in details else 8
            details += [heading] if take else []
        elif take and MESSAGE_END.match(l):
            take = 0
        elif take and l.strip():
            details.append(f'    {l.strip()}')
            take -= 1
        if m := FILES_SUMMARY.match(l):
            failed_files = re.search(r'(\d+) failed', l)
            summary = f'{failed_files.group(1) if failed_files else 0} failed of {m.group(2) or m.group(3)} files'
    for f in files:
        print(f'FAIL {f}')
    for d in details if a.files else []:
        print(d)
    print(f'- unit: {summary or "no summary"}' + (f'; exit {code}' if code else ''))
    print(f'exit {code}, log {path}')


def answers(port):
    """True when something accepts a connection on localhost:<port>, over IPv4 or IPv6."""
    for host in ('127.0.0.1', '::1'):
        with contextlib.suppress(OSError), socket.create_connection((host, port), timeout=0.2):
            return True
    return False


def cmd_port(a):
    for port in range(a.start, a.start + 100, 2):
        if not answers(port) and not answers(port + 1):
            print(port)
            return
    raise Fail(f'No free port pair in {a.start}..{a.start + 99}.')


def pid_file(port):
    return os.path.join(tempfile.gettempdir(), f'loop-serve-{port}.pid')


def stop_server(port):
    """Stop the server serve started on <port>. False when it started none."""
    path = pid_file(port)
    if not os.path.exists(path):
        return False
    # Its own session, so the group holds pnpm and the server it spawned.
    with contextlib.suppress(ProcessLookupError):
        os.killpg(int(read(path)), signal.SIGTERM)
    os.remove(path)
    return True


def cmd_serve(a):
    if a.stop:
        print(f'stopped {a.port}' if stop_server(a.port) else f'no server started on {a.port}')
        return
    try:
        scripts = json.loads(read('package.json')).get('scripts', {})
    except (OSError, ValueError):
        scripts = {}
    if 'validation:server' not in scripts:
        print('no validation:server script: every Playwright call starts its own server')
        return
    if answers(a.port):
        raise Fail(f'Something already answers on {a.port}. Run port again.')
    log = os.path.join(tempfile.mkdtemp(prefix='run-'), 'server.log')
    with open(log, 'w') as f:
        p = subprocess.Popen(['pnpm', 'run', 'validation:server'], env={**os.environ, 'VALIDATION_PORT': str(a.port)},
                             stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, start_new_session=True)
    write(pid_file(a.port), str(p.pid))
    deadline = time.time() + 180
    while not answers(a.port):
        if p.poll() is not None or time.time() > deadline:
            stop_server(a.port)
            raise Fail(f'The server did not answer on {a.port}. Log: {log}')
        time.sleep(0.5)
    print(f'serving {a.port}, log {log}')


def main(argv=None):
    p = argparse.ArgumentParser(prog='loop.py', description=__doc__.split('\n')[0])
    sub = p.add_subparsers(dest='sub', required=True)
    s = sub.add_parser('set-attribution')
    s.add_argument('--commit', required=True)
    s.add_argument('--pr', required=True)
    s = sub.add_parser('commit')
    s.add_argument('subject')
    s.add_argument('paths', nargs='*')
    s.add_argument('--body')
    s.add_argument('--allow-empty', action='store_true')
    s = sub.add_parser('since')
    s.add_argument('pattern')
    s.add_argument('--mine')
    for c in ('plan-gate', 'find-task', 'cleanup'):
        sub.add_parser(c).add_argument('feature')
    s = sub.add_parser('start')
    s.add_argument('feature')
    s.add_argument('task')
    s.add_argument('branch')
    s = sub.add_parser('row')
    for arg in ('run_dir', 'stage', 'agent', 'result'):
        s.add_argument(arg)
    s.add_argument('--check')
    s.add_argument('--file')
    s.add_argument('--usage', default='')
    s.add_argument('--with', dest='paths', nargs='*', default=[])
    for c in ('round-plan', 'carry'):
        sub.add_parser(c).add_argument('run_dir')
    sub.add_parser('inert').add_argument('base')
    s = sub.add_parser('baseline')
    s.add_argument('feature')
    s.add_argument('base')
    s = sub.add_parser('pr-body')
    s.add_argument('feature')
    s.add_argument('task')
    s = sub.add_parser('pr-comment')
    for arg in ('feature', 'task', 'number'):
        s.add_argument(arg)
    s = sub.add_parser('section')
    s.add_argument('files', nargs='+')
    s.add_argument('-H', '--heading', action='append')
    s.add_argument('--bare', action='store_true')
    s.add_argument('--subheads', action='store_true')
    s.add_argument('--preamble', action='store_true')
    s = sub.add_parser('findings')
    s.add_argument('file')
    s.add_argument('--status', default='open,reopened')
    s.add_argument('--owner')
    s.add_argument('--label')
    s.add_argument('--titles', action='store_true')
    s.add_argument('--count', action='store_true')
    sub.add_parser('count').add_argument('file')
    s = sub.add_parser('readiness-set')
    s.add_argument('feature')
    s.add_argument('--applies', default='')
    s = sub.add_parser('run')
    s.add_argument('name')
    s.add_argument('--grep')
    s.add_argument('--tail', type=int)
    s.add_argument('--count', action='store_true')
    s.add_argument('--since')
    s = sub.add_parser('unit')
    s.add_argument('files', nargs='*')
    s.add_argument('-t', dest='title')
    s.add_argument('--related', action='store_true')
    sub.add_parser('port').add_argument('start', type=int)
    s = sub.add_parser('serve')
    s.add_argument('port', type=int)
    s.add_argument('--stop', action='store_true')
    argv = sys.argv[1:] if argv is None else argv
    split = argv.index('--') if '--' in argv else len(argv)
    a = p.parse_args(argv[:split])
    a.cmd = argv[split + 1:]
    try:
        globals()['cmd_' + a.sub.replace('-', '_')](a)
    except Fail as e:
        print(e, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
