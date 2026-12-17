<p align="center"><img src="images/hero.svg" alt="sukuna" width="720"></p>

# sukuna: samples

<p align="center"><b>The sukuna samples lane: 5 of 30 Harbor task bundles.</b></p>

<p align="center"><a href="#task-overview"><img src="https://img.shields.io/badge/bundles-5_of_30-845EF7" alt="bundles: 5 of 30"></a> <a href="#task-overview"><img src="https://img.shields.io/badge/sealed-5-845EF7" alt="sealed: 5"></a> <a href="#task-overview"><img src="https://img.shields.io/badge/measured-4_of_5%2C_4_unattested-845EF7" alt="measured: 4 of 5, 4 unattested"></a> <a href="#task-overview"><img src="https://img.shields.io/badge/grandfathered--advisory-5-845EF7" alt="grandfathered-advisory: 5"></a></p>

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
| Bundles | 5 of 30 |
| Sealed | 5 of 5 |
| Registrations | sample (5) |
| Audit verdicts | clean (5) |
| Harbor schema | 1.4 (5) |

Pass rates are measured by the trials recorded in each bundle, not by a signed pilot, and no tier is claimed.

A model marked unattested counts trials the bundle held when it was sealed, and no execution attestation binds them.

| Bundle | Model | Trials | Successes | pass@1 | pass@5 |
| --- | --- | --- | --- | --- | --- |
| 0d1028fe-8a7f-51cb-bd5f-1cc8879e46b6 | claude-opus-5-5 (unattested) | 1 | 0 | 0.00 | - |
| 9f1c2e7a-4b6d-5e83-a0c1-7d2f8b3e6a41 | claude-opus-5-5 (unattested) | 1 | 0 | 0.00 | - |
| da772d11-fdca-50e0-aeac-cef2663b624b | not yet measured | - | - | - | - |
| ee57f383-280f-5390-9e39-8d7878107a40 | claude-opus-5-5 (unattested) | 1 | 0 | 0.00 | - |
| 3ee3e470-69b8-5419-a2de-933fb9cbe7fc | claude-opus-5-5 (unattested) | 1 | 0 | 0.00 | - |

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#131a33","primaryTextColor":"#e8ecff","primaryBorderColor":"#845EF7","lineColor":"#22d3ee","fontFamily":"monospace"}}}%%
xychart-beta
    x-axis ["claude-opus-5-5 (unattested)"]
    y-axis "pass@1" 0 --> 1
    bar [0.00]
```

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#131a33","primaryTextColor":"#e8ecff","primaryBorderColor":"#845EF7","lineColor":"#22d3ee","fontFamily":"monospace"}}}%%
xychart-beta
    x-axis ["mcp", "stateful", "tool-calling", "cross-server", "post-close-correction", "red-line", "rolling-window", "dated-revision", "allergen", "audit"]
    y-axis 0 --> 5
    bar [5, 4, 4, 3, 3, 3, 3, 2, 1, 1]
```

The verdict is the audit outcome recorded at the sealed digest, and `none` means no verdict has landed for that digest yet. Only an authoring run removes a bundle from this lane, so removal waits for the next one.

| uuid | Verdict | Sealed digest | Stream |
| --- | --- | --- | --- |
| 0d1028fe-8a7f-51cb-bd5f-1cc8879e46b6 | clean | `386c63f4cb249630b0361637864a1399949873c802afc4508ef7f2d4d260ed26` | forge-krishna-bairagi-20261130t162952z-406f0c |
| 9f1c2e7a-4b6d-5e83-a0c1-7d2f8b3e6a41 | clean | `558cee60ba03c843139972fc395b276901a7ed06f3ca07b19a12b774651c6f78` | forge-krishna-bairagi-20261130t162952z-406f0c |
| da772d11-fdca-50e0-aeac-cef2663b624b | clean | `b36145d643cad478f971d09b4acb45fbce05975896cf737964c6598bfeb8fd79` | forge-krishna-bairagi-20261130t162952z-406f0c |
| ee57f383-280f-5390-9e39-8d7878107a40 | clean | `db838fdc4328c39c760d976df576c8a4011fd6b98eac63fb4eb1a4b694540ccd` | forge-krishna-bairagi-20261130t162952z-406f0c |
| 3ee3e470-69b8-5419-a2de-933fb9cbe7fc | clean | `2190d6476a7c360238aafe6b0f95e1dabe44f428fc0855ff7cdb300d26866266` | forge-krishna-bairagi-20261130t162952z-406f0c |

| Keyword | Bundles |
| --- | --- |
| mcp | 5 |
| stateful | 4 |
| tool-calling | 4 |
| cross-server | 3 |
| post-close-correction | 3 |
| red-line | 3 |
| rolling-window | 3 |
| dated-revision | 2 |
| allergen | 1 |
| audit | 1 |
| cross-modal-evidence | 1 |
| dated-edition | 1 |
| drivers-hours | 1 |
| fault-tolerance | 1 |
| fixpoint | 1 |
| flight-time-limitations | 1 |
| food-safety | 1 |
| graph-closure | 1 |
| image-and-audio-evidence | 1 |
| long-horizon | 1 |
| mass-balance | 1 |
| mid-run-world-change | 1 |
| multi-server | 1 |
| multimodal | 1 |
| prompt-injection-resistance | 1 |
| recall | 1 |
| record-writeback | 1 |
| safe-staffing | 1 |
| temporal-rules | 1 |
| text-only | 1 |

| Bundle | Task | Keywords | Registration | Sealed at |
| --- | --- | --- | --- | --- |
| [`0d1028fe-8a7f-51cb-bd5f-1cc8879e46b6`](0d1028fe-8a7f-51cb-bd5f-1cc8879e46b6/) | `ethara/901008e0-7e98-4eb5-93f5-0f656ef4808b` | allergen, fixpoint, food-safety, graph-closure, mass-balance, mcp, mid-run-world-change, recall, stateful, tool-calling | sample | 2026-12-02T03:11:33Z |
| [`9f1c2e7a-4b6d-5e83-a0c1-7d2f8b3e6a41`](9f1c2e7a-4b6d-5e83-a0c1-7d2f8b3e6a41/) | `ethara/9f1c2e7a-4b6d-5e83-a0c1-7d2f8b3e6a41` | cross-server, dated-revision, flight-time-limitations, mcp, post-close-correction, red-line, rolling-window, stateful, tool-calling | sample | 2026-12-02T13:03:54Z |
| [`da772d11-fdca-50e0-aeac-cef2663b624b`](da772d11-fdca-50e0-aeac-cef2663b624b/) | `ethara/eb72fb4a-817e-4da7-9ce7-f327be985473` | cross-server, dated-revision, mcp, multimodal, post-close-correction, red-line, rolling-window, safe-staffing, stateful, tool-calling | sample | 2026-12-02T17:12:59Z |
| [`ee57f383-280f-5390-9e39-8d7878107a40`](ee57f383-280f-5390-9e39-8d7878107a40/) | `ethara/ee57f383-280f-5390-9e39-8d7878107a40` | cross-server, dated-edition, drivers-hours, mcp, post-close-correction, red-line, rolling-window, stateful, text-only, tool-calling | sample | 2026-12-02T17:55:32Z |
| [`3ee3e470-69b8-5419-a2de-933fb9cbe7fc`](3ee3e470-69b8-5419-a2de-933fb9cbe7fc/) | `ethara/3ee3e470-69b8-5419-a2de-933fb9cbe7fc` | audit, cross-modal-evidence, fault-tolerance, image-and-audio-evidence, long-horizon, mcp, multi-server, prompt-injection-resistance, record-writeback, temporal-rules | sample | 2026-12-02T21:59:52Z |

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
