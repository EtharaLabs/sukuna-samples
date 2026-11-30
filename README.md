<p align="center"><img src="images/hero.svg" alt="sukuna" width="720"></p>

# sukuna: samples

<p align="center"><b>The sukuna samples lane: 3 of 30 Harbor task bundles.</b></p>

<p align="center"><a href="#task-overview"><img src="https://img.shields.io/badge/bundles-3_of_30-845EF7" alt="bundles: 3 of 30"></a> <a href="#task-overview"><img src="https://img.shields.io/badge/sealed-0-845EF7" alt="sealed: 0"></a> <a href="#task-overview"><img src="https://img.shields.io/badge/measured-3_of_3-845EF7" alt="measured: 3 of 3"></a></p>

<p align="center"><sub><a href="#research-paper">Research paper</a> | <a href="#research-problem-statement">Research problem statement</a> | <a href="#research-experimentation-design">Research experimentation design</a> | <a href="#task-overview">Task overview</a> | <a href="#harbor-format-walkthrough">Harbor format walkthrough</a> | <a href="#contact">Contact</a></sub></p>

## Research paper

_Not yet written._

## Research problem statement

_Not yet written._

## Research experimentation design

_Not yet written._

## Task overview

The public sample of this corpus: at most 30 Harbor task bundles, anchors first, then in seal order.

Each bundle is one Harbor task in a directory named by its content-derived uuid5, so the name doubles as an integrity check. This page is rendered from the resident bundles on every reconcile; a value a bundle does not carry reads `absent`, and the page never fills one in.

| Property | Value |
| --- | --- |
| Bundles | 3 of 30 |
| Sealed | 0 of 3 |
| Registrations | unregistered (3) |
| Audit verdicts | none (3) |
| Harbor schema | 1.4 (3) |

Pass rates are measured by the trials recorded in each bundle, not by a signed pilot, and no tier is claimed.

| Bundle | Model | Trials | Successes | pass@1 | pass@5 |
| --- | --- | --- | --- | --- | --- |
| 3ee3e470-69b8-5419-a2de-933fb9cbe7fc | claude-opus-5-5 | 1 | 0 | 0.00 | - |
| 9f1c2e7a-4b6d-5e83-a0c1-7d2f8b3e6a41 | claude-opus-5-5 | 1 | 0 | 0.00 | - |
| ee57f383-280f-5390-9e39-8d7878107a40 | claude-opus-5-5 | 1 | 0 | 0.00 | - |

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#131a33","primaryTextColor":"#e8ecff","primaryBorderColor":"#845EF7","lineColor":"#22d3ee","fontFamily":"monospace"}}}%%
xychart-beta
    x-axis ["claude-opus-5-5"]
    y-axis "pass@1" 0 --> 1
    bar [0.00]
```

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#131a33","primaryTextColor":"#e8ecff","primaryBorderColor":"#845EF7","lineColor":"#22d3ee","fontFamily":"monospace"}}}%%
xychart-beta
    x-axis ["mcp", "cross-server", "post-close-correction", "red-line", "rolling-window", "stateful", "tool-calling", "audit", "cross-modal-evidence", "dated-edition"]
    y-axis 0 --> 3
    bar [3, 2, 2, 2, 2, 2, 2, 1, 1, 1]
```

The verdict is the audit outcome recorded at the sealed digest, and `none` means no verdict has landed for that digest yet. Only an authoring run removes a bundle from this lane, so removal waits for the next one.

| uuid | Verdict | Sealed digest | Stream |
| --- | --- | --- | --- |
| 3ee3e470-69b8-5419-a2de-933fb9cbe7fc | none | absent | none |
| 9f1c2e7a-4b6d-5e83-a0c1-7d2f8b3e6a41 | none | absent | none |
| ee57f383-280f-5390-9e39-8d7878107a40 | none | absent | none |

| Keyword | Bundles |
| --- | --- |
| mcp | 3 |
| cross-server | 2 |
| post-close-correction | 2 |
| red-line | 2 |
| rolling-window | 2 |
| stateful | 2 |
| tool-calling | 2 |
| audit | 1 |
| cross-modal-evidence | 1 |
| dated-edition | 1 |
| dated-revision | 1 |
| drivers-hours | 1 |
| fault-tolerance | 1 |
| flight-time-limitations | 1 |
| image-and-audio-evidence | 1 |
| long-horizon | 1 |
| multi-server | 1 |
| prompt-injection-resistance | 1 |
| record-writeback | 1 |
| temporal-rules | 1 |
| text-only | 1 |

| Bundle | Task | Keywords | Registration | Sealed at |
| --- | --- | --- | --- | --- |
| [`3ee3e470-69b8-5419-a2de-933fb9cbe7fc`](3ee3e470-69b8-5419-a2de-933fb9cbe7fc/) | `ethara/3ee3e470-69b8-5419-a2de-933fb9cbe7fc` | audit, cross-modal-evidence, fault-tolerance, image-and-audio-evidence, long-horizon, mcp, multi-server, prompt-injection-resistance, record-writeback, temporal-rules | unregistered | unsealed |
| [`9f1c2e7a-4b6d-5e83-a0c1-7d2f8b3e6a41`](9f1c2e7a-4b6d-5e83-a0c1-7d2f8b3e6a41/) | `ethara/9f1c2e7a-4b6d-5e83-a0c1-7d2f8b3e6a41` | cross-server, dated-revision, flight-time-limitations, mcp, post-close-correction, red-line, rolling-window, stateful, tool-calling | unregistered | unsealed |
| [`ee57f383-280f-5390-9e39-8d7878107a40`](ee57f383-280f-5390-9e39-8d7878107a40/) | `ethara/ee57f383-280f-5390-9e39-8d7878107a40` | cross-server, dated-edition, drivers-hours, mcp, post-close-correction, red-line, rolling-window, stateful, text-only, tool-calling | unregistered | unsealed |

## Harbor format walkthrough

| Entry | Role |
| --- | --- |
| `task.toml` | runner manifest |
| `instruction.md` | objective the agent reads |
| `environment/` | agent sandbox image |
| `tests/` | verifier, hidden from the agent |
| `solution/` | private oracle |
| `solution/trials/` | recorded trial outputs, hidden from the solver |

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#131a33","primaryTextColor":"#e8ecff","primaryBorderColor":"#845EF7","lineColor":"#22d3ee","fontFamily":"monospace"}}}%%
flowchart LR
    bundle["&lt;uuid&gt;/"]
    bundle --> n0["task.toml<br/>runner manifest"]
    bundle --> n1["instruction.md<br/>objective the agent reads"]
    bundle --> n2["environment/<br/>agent sandbox image"]
    bundle --> n3["tests/<br/>verifier, hidden from the agent"]
    bundle --> n4["solution/<br/>private oracle"]
```

1. `task.toml` declares the schema, the metadata, the agent, and the environment.
2. `instruction.md` is what the agent reads.
3. `environment/` builds the sandbox the agent works in.
4. `tests/` grades the result.
5. `solution/` is the private oracle.
6. Run one bundle with Harbor against its directory: `harbor run -p <bundle> -a <agent> -e docker`.

Each bundle directory is a complete Harbor task: `task.toml` is the runner manifest, `instruction.md` the objective, `environment/` the sandbox image, and `tests/` the verifier. Point a Harbor runner at one bundle directory to reproduce it; `solution/` stays private.

## Contact

[research@ethara.ai](mailto:research@ethara.ai)

Copyright (c) 2026 Green Rider Technology LLP (Ethara AI). All rights reserved.
