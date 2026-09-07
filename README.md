# agent-sandbox

**Every pull request in this repository was written by an autonomous AI agent.
Nobody prompted it.**

A human wrote the issues. That is all. The rest — reading the issue, writing the
code, writing the tests, reviewing the work, opening the pull request — was done by
a system of three scheduled agents running on [Flyte](https://www.union.ai/docs/v2/flyte/).

The agents live in [**flyte-agent-loop**](https://github.com/unionai-oss/flyte-agent-loop).
This repository is only their workspace.

## How it works

Three pipelines wake up on a schedule. They share a durable memory, so they learn
from what they did before.

```mermaid
flowchart LR
    t1["cron 5 min"] --> builder
    t2["cron 5 min"] --> reviewer
    t3["cron 10 min"] --> distiller

    builder["builder<br/>writes the code"]
    reviewer["reviewer<br/>fixes the PRs"]
    distiller["distiller<br/>consolidates lessons"]

    github[("this repo<br/>issues + PRs")]
    memory[("shared memory")]

    github -->|reads issues| builder
    builder -->|opens a PR| github
    github -->|reads comments| reviewer
    reviewer -->|pushes fixes| github

    builder -->|writes its run| memory
    reviewer -->|writes its run| memory
    memory -->|history| distiller
    distiller -->|lessons| memory
    memory -.->|context| builder
    memory -.->|context| reviewer
```

The dotted arrows are what matter: the **loop closes**. The distiller reads the
history of past runs and turns it into lessons. The builder and the reviewer read
those lessons as context on their next run. The system does not repeat the same
mistake forever.

## What happens to one issue

Here the order matters — each step depends on the one before it.

```mermaid
sequenceDiagram
    participant C as Cron
    participant B as builder
    participant V as verifier
    participant G as GitHub

    C->>B: wake up (every 5 min)
    B->>G: list open issues
    B->>G: post a "dibs" marker
    Note over B,G: claims the issue —<br/>other runs skip it
    B->>B: stage the files
    B->>V: submit the proposal
    alt verified
        V-->>B: verified = true
        B->>G: commit + open the PR
    else rejected
        V-->>B: verified = false + notes
        B->>B: try again (up to 3 times)
    end
    B->>B: record the run in memory
```

## The three pipelines

| Pipeline | Every | What it does |
| --- | --- | --- |
| `builder` | 5 min | Claims an issue, writes the code and the tests, gets it verified, opens a PR |
| `reviewer` | 5 min | Claims one of the agent's PRs, reads the comments, pushes fixes |
| `distiller` | 10 min | Reads the run history, consolidates lessons, publishes metrics |

The `builder` has a second mode: if an issue describes a specification rather than a
task, it **breaks it down** into sub-issues linked by their dependencies, instead of
writing code.

## What makes it more than a demo

### The verifier — nothing ships without a second opinion

The agent that writes the code never publishes directly. It **proposes** a set of
files. A second, stricter agent checks that the work is correct and complete, and
returns `{"verified": true/false, "notes": "..."}`.

The PR is opened only if the work passes. Otherwise the notes are fed back and the
agent tries again — up to three times. After three failures it posts the notes on
the issue and releases its claim, so a later run can pick the issue up.

### Dibs — two agents never work on the same thing

The schedules overlap: a run can start while another one is still going. So before
doing any work, a run posts an invisible HTML comment on the issue:

```
<!-- flyte-agent-loop:dibs v1 op=claim kind=issue agent=<id> run=<run> until=<date> -->
```

Later runs read these markers and skip anything already claimed. A claim expires
after 30 minutes, or is released explicitly. If two runs claim at the exact same
moment, the earliest claim wins and the loser stands down *before* wasting a model
call.

This is **best-effort, not a lock** — GitHub comments have no atomic
compare-and-swap. So the builder adds one more guard: right before opening a pull
request, it checks again that no other PR already exists for that issue.

### Shared memory — the system learns

Two separate memory stores, with different writers:

- `<key>-runs` — one file per run. Written by the builder and the reviewer.
- `<key>-context` — the consolidated lessons. Written **only** by the distiller.

The split is not cosmetic. `save()` re-uploads the whole local tree, so with a single
store a builder run could silently overwrite lessons the distiller had just written.

## Running it yourself

Everything runs on a **Flyte devbox** — a full single-node Flyte cluster in Docker,
with schedules, reports and containerised tasks, but nothing to provision.

```bash
flyte start devbox
python -m flyte_agent_loop.deploy   # deploys the tasks and activates the crons
```

Setup instructions are in the
[flyte-agent-loop README](https://github.com/unionai-oss/flyte-agent-loop#readme).

Two things worth knowing before you start:

- **Check your disk.** Below 10% free space, kubelet marks the node
  `DiskPressure` and every Flyte pod stays `Pending`. The only visible symptom is a
  connection reset on port 30080 — nothing points at the disk. Run `df -h /` first
  and keep about 25 GB free.
- **Check your token.** A fine-grained GitHub PAT is read-only by default. It needs
  **Contents**, **Issues**, **Pull requests** and **Discussions** set to *Read and
  write*. Note that closing an issue requires `pull_requests=write` on top of
  `issues=write`, which is not obvious. Allow about a minute for GitHub to propagate
  the change.
