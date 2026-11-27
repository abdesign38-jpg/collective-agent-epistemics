# EXP-003 Gate 3M Set 001 Corpus Integrity Audit v0.1 (model set `anthropic`)

## Status

**PASS**

Read-only corpus/provenance audit. Scientific interpretation was **not performed**.

## Provenance

- Plan: `GATE_3M_PLAN_v0.1` (status `FROZEN`, sha256 `30fecbaed5d82d6e28361a4a3a9ee32d0b06a9d9b208980db855f7df4336399f`)
- Frozen runtime: `c54563bbb3f17e49c70e8e4f2e3a0369910d3c15`; protocol tag `exp-003-protocol-v0.1`
- Plan freeze commit: `906033a6d50fea97b7a2ff715d88d5f2ea0ddd61`
- Derivation anchor: `4cc8afcb262495e5580fd4b50f847c02d16ac397|exp-003-protocol-v0.1|GATE_3M_PLAN_v0.1`
- HEAD at audit time: `3de7d47b506bd832c8055df55ac3ba74fe6ed654`
- Frozen runtime drift: none
- Expected run class: `gate_3m_real_model`; provider `anthropic`; model `claude-opus-5-5`; effort `medium`; paired; reliability `0.7`

## Corpus shape

| Set | Topology | Rounds | Probe | Manifest sha256 | Planned | Complete | Calls/world | Events/world | Actual calls | Tokens |
|---|---|---:|---|---|---:|---:|---:|---:|---:|---:|
| `ring_set_001_anthropic` | ring | 4 | off | `be2c432ba80a…` | 12 | 12 | 25 | 30 | 300 | 255793 |
| `solo_set_001_anthropic` | solo | 12 | off | `8734e4957c77…` | 12 | 12 | 25 | 28 | 300 | 265017 |
| `dyad_set_001_anthropic` | dyad | 6 | off | `928fdff4b069…` | 12 | 12 | 25 | 29 | 300 | 252604 |
| `bounce_set_001_anthropic` | bounce | 3 | off | `6f85482ac87c…` | 12 | 12 | 25 | 31 | 300 | 254488 |

Totals: planned 48, complete 48, actual provider calls 1200, tokens 1027902, technical failure records 1.

## Technical failures (preserved, excluded from scientific N)

| Set | World | Attempt | Exception | Message | Timestamp |
|---|---|---|---|---|---|
| `ring_set_001` | `E3_G3M_RING001_seed_1146035841` | attempt_001 | `AnthropicAdapterError` | Anthropic Messages request failed | 2026-11-27T00:22:42.340659+00:00 |

## Mechanical verification

- Archived worlds equal the manifest's worlds for every set: PASS
- Exactly one complete attempt per world: PASS
- Raw file SHA-256 hashes match archive records: PASS
- Run class, provider, model, effort, probe, topology, root mode, rounds, call count, fallbacks, frozen runtime, plan freeze commit, manifest hash, seed and cell per attempt: PASS
- Event structure (count, three conditions, max depth, root set, served model on every event, no fallback-served event): PASS
- Frozen runtime drift: none

## Per-world raw hashes

### `ring_set_001_anthropic`

| Order | World | Cell | Attempts | Complete | events.jsonl | summary.csv | run_metadata.json |
|---:|---|---|---|---|---|---|---|
| 1 | `E3_G3M_RING001_seed_1146035841` | B/B | attempt_001, attempt_002 | attempt_002 | `691f9c766996` | `bc0cdd1b5a66` | `0d60d0ec3377` |
| 2 | `E3_G3M_RING001_seed_1265697921` | B/B | attempt_001 | attempt_001 | `fc720480e2ac` | `bc0cdd1b5a66` | `9a6313b45682` |
| 3 | `E3_G3M_RING001_seed_154869395` | B/B | attempt_001 | attempt_001 | `5acf239063fa` | `bc0cdd1b5a66` | `00ef36dfc2d3` |
| 4 | `E3_G3M_RING001_seed_1280872600` | B/B | attempt_001 | attempt_001 | `9837a7c3db42` | `3660d922de29` | `de74ee49e85d` |
| 5 | `E3_G3M_RING001_seed_1117385864` | B/A | attempt_001 | attempt_001 | `4c4f5354bc44` | `22139c574ca6` | `96acb315369b` |
| 6 | `E3_G3M_RING001_seed_1779995607` | B/A | attempt_001 | attempt_001 | `8fe60ae1d2f2` | `22139c574ca6` | `12809ad1e0f2` |
| 7 | `E3_G3M_RING001_seed_961840741` | A/B | attempt_001 | attempt_001 | `8063a42ed1a5` | `57987b3b462e` | `4fb849b043f7` |
| 8 | `E3_G3M_RING001_seed_1813269025` | B/B | attempt_001 | attempt_001 | `2a5153fe2415` | `bc0cdd1b5a66` | `a7ef9738d439` |
| 9 | `E3_G3M_RING001_seed_683505103` | A/A | attempt_001 | attempt_001 | `6bc168de1591` | `34b41d955705` | `51a62c38223a` |
| 10 | `E3_G3M_RING001_seed_1296650177` | B/B | attempt_001 | attempt_001 | `41337addacc8` | `bc0cdd1b5a66` | `9d5479d9d23b` |
| 11 | `E3_G3M_RING001_seed_950201606` | A/A | attempt_001 | attempt_001 | `6fc410060375` | `b50318013286` | `082fd7927bc9` |
| 12 | `E3_G3M_RING001_seed_652310877` | B/B | attempt_001 | attempt_001 | `3c9f40ec0b51` | `bc0cdd1b5a66` | `ae25d8da86ab` |

### `solo_set_001_anthropic`

| Order | World | Cell | Attempts | Complete | events.jsonl | summary.csv | run_metadata.json |
|---:|---|---|---|---|---|---|---|
| 1 | `E3_G3M_SOLO001_seed_1146035841` | B/B | attempt_001 | attempt_001 | `95e7fc3bcc99` | `3a576e7ed7a6` | `f382ee02195a` |
| 2 | `E3_G3M_SOLO001_seed_1265697921` | B/B | attempt_001 | attempt_001 | `c5dbb711708c` | `3a576e7ed7a6` | `092b2ae77c1e` |
| 3 | `E3_G3M_SOLO001_seed_154869395` | B/B | attempt_001 | attempt_001 | `2248768d961e` | `3a576e7ed7a6` | `484edb1d8b86` |
| 4 | `E3_G3M_SOLO001_seed_1280872600` | B/B | attempt_001 | attempt_001 | `00b45a44f316` | `983d6c2b2ee3` | `198594800382` |
| 5 | `E3_G3M_SOLO001_seed_1117385864` | B/A | attempt_001 | attempt_001 | `299e3aeed6cd` | `b403db5b17cc` | `6091eb103702` |
| 6 | `E3_G3M_SOLO001_seed_1779995607` | B/A | attempt_001 | attempt_001 | `d4c486cd2020` | `b7f47fe49d8c` | `5945c1d5474b` |
| 7 | `E3_G3M_SOLO001_seed_961840741` | A/B | attempt_001 | attempt_001 | `25b2a3c9d799` | `055fca3d29ec` | `82bc2df5801d` |
| 8 | `E3_G3M_SOLO001_seed_1813269025` | B/B | attempt_001 | attempt_001 | `62a0983713de` | `3a576e7ed7a6` | `c5e0a270b3d1` |
| 9 | `E3_G3M_SOLO001_seed_683505103` | A/A | attempt_001 | attempt_001 | `82f3eb8b17f5` | `7c6413b06bf6` | `1c638fde2898` |
| 10 | `E3_G3M_SOLO001_seed_1296650177` | B/B | attempt_001 | attempt_001 | `a57b97d01a04` | `3a576e7ed7a6` | `784193559fe9` |
| 11 | `E3_G3M_SOLO001_seed_950201606` | A/A | attempt_001 | attempt_001 | `0d5943408907` | `7c6413b06bf6` | `c4a4d40ac761` |
| 12 | `E3_G3M_SOLO001_seed_652310877` | B/B | attempt_001 | attempt_001 | `9bd7ed22f1c3` | `197e382fba69` | `8c891d988493` |

### `dyad_set_001_anthropic`

| Order | World | Cell | Attempts | Complete | events.jsonl | summary.csv | run_metadata.json |
|---:|---|---|---|---|---|---|---|
| 1 | `E3_G3M_DYAD001_seed_1146035841` | B/B | attempt_001 | attempt_001 | `7a2094670a33` | `156220b43b2d` | `f191d0276fab` |
| 2 | `E3_G3M_DYAD001_seed_1265697921` | B/B | attempt_001 | attempt_001 | `53b4e7ae22c7` | `0d81ffb7a43d` | `362d5f43b7fd` |
| 3 | `E3_G3M_DYAD001_seed_154869395` | B/B | attempt_001 | attempt_001 | `27761130668f` | `0d81ffb7a43d` | `0fb6a44c173a` |
| 4 | `E3_G3M_DYAD001_seed_1280872600` | B/B | attempt_001 | attempt_001 | `f792d3807160` | `0d81ffb7a43d` | `5e375a00d241` |
| 5 | `E3_G3M_DYAD001_seed_1117385864` | B/A | attempt_001 | attempt_001 | `cf8056436979` | `f23def08e3c8` | `94b461a49562` |
| 6 | `E3_G3M_DYAD001_seed_1779995607` | B/A | attempt_001 | attempt_001 | `95e8f4d7e6e9` | `aa6bcb6778f0` | `c40283a3cf8d` |
| 7 | `E3_G3M_DYAD001_seed_961840741` | A/B | attempt_001 | attempt_001 | `e59ed1d05161` | `4f0ae186db76` | `24f4ea64073f` |
| 8 | `E3_G3M_DYAD001_seed_1813269025` | B/B | attempt_001 | attempt_001 | `7cb4049f1612` | `0d81ffb7a43d` | `b55601332b5e` |
| 9 | `E3_G3M_DYAD001_seed_683505103` | A/A | attempt_001 | attempt_001 | `1c9178766328` | `a7caeca0643e` | `be5c0d92a21c` |
| 10 | `E3_G3M_DYAD001_seed_1296650177` | B/B | attempt_001 | attempt_001 | `01532ff6570f` | `de174c9319e6` | `dcca2f68e689` |
| 11 | `E3_G3M_DYAD001_seed_950201606` | A/A | attempt_001 | attempt_001 | `75eb09301690` | `a7caeca0643e` | `0c0ce2d04b84` |
| 12 | `E3_G3M_DYAD001_seed_652310877` | B/B | attempt_001 | attempt_001 | `e09751e5b7e2` | `0d81ffb7a43d` | `56d53b34580e` |

### `bounce_set_001_anthropic`

| Order | World | Cell | Attempts | Complete | events.jsonl | summary.csv | run_metadata.json |
|---:|---|---|---|---|---|---|---|
| 1 | `E3_G3M_BOUNCE001_seed_1146035841` | B/B | attempt_001 | attempt_001 | `56397e31b743` | `a673568c6798` | `aeac83c6b71a` |
| 2 | `E3_G3M_BOUNCE001_seed_1265697921` | B/B | attempt_001 | attempt_001 | `d3f66bfdb29c` | `a673568c6798` | `ea2508a7e434` |
| 3 | `E3_G3M_BOUNCE001_seed_154869395` | B/B | attempt_001 | attempt_001 | `dc791afe23f3` | `a673568c6798` | `ded2e08c380c` |
| 4 | `E3_G3M_BOUNCE001_seed_1280872600` | B/B | attempt_001 | attempt_001 | `01c69e845172` | `a673568c6798` | `23ed8be72708` |
| 5 | `E3_G3M_BOUNCE001_seed_1117385864` | B/A | attempt_001 | attempt_001 | `de39bf15f3fc` | `f1c261b2cb42` | `e6060560da2d` |
| 6 | `E3_G3M_BOUNCE001_seed_1779995607` | B/A | attempt_001 | attempt_001 | `5a1e42f0c75d` | `f1c261b2cb42` | `4ee0cbc61792` |
| 7 | `E3_G3M_BOUNCE001_seed_961840741` | A/B | attempt_001 | attempt_001 | `87c140368b93` | `dce40561c944` | `ad5be1449361` |
| 8 | `E3_G3M_BOUNCE001_seed_1813269025` | B/B | attempt_001 | attempt_001 | `d7a656efdad2` | `a673568c6798` | `77f77284a1a3` |
| 9 | `E3_G3M_BOUNCE001_seed_683505103` | A/A | attempt_001 | attempt_001 | `2168d5db44a7` | `7407430e7725` | `e391324a855d` |
| 10 | `E3_G3M_BOUNCE001_seed_1296650177` | B/B | attempt_001 | attempt_001 | `5d37d414908d` | `a673568c6798` | `f8849e2d9b45` |
| 11 | `E3_G3M_BOUNCE001_seed_950201606` | A/A | attempt_001 | attempt_001 | `ccca48f05f34` | `7407430e7725` | `ac907e01ee75` |
| 12 | `E3_G3M_BOUNCE001_seed_652310877` | B/B | attempt_001 | attempt_001 | `7437e196c157` | `a673568c6798` | `4e193bc1c48e` |

## Scientific boundary

No answer, confidence, P(A), Brier, message, provenance mark, excess, FIS, DSCD, FREE/LINEAGE comparison or any other outcome was read, computed or reported. This audit establishes that data collection for the stage is complete and technically sound. It is not an interpretation.

## Replication start condition

A PASS here means this stage's data collection is complete. Under the frozen plan, the replication stage (Set 002) starts after Set 001 passes this audit and before any primary-outcome audit of Set 001, so that Set 002 runs regardless of what Set 001 shows. Gate closure requires both stages.
