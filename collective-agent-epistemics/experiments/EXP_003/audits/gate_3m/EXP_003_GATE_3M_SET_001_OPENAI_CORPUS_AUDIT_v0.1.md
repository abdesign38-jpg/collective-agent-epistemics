# EXP-003 Gate 3M Set 001 Corpus Integrity Audit v0.1 (model set `openai`)

## Status

**PASS**

Read-only corpus/provenance audit. Scientific interpretation was **not performed**.

## Provenance

- Plan: `GATE_3M_PLAN_v0.1` (status `FROZEN`, sha256 `30fecbaed5d82d6e28361a4a3a9ee32d0b06a9d9b208980db855f7df4336399f`)
- Frozen runtime: `c54563bbb3f17e49c70e8e4f2e3a0369910d3c15`; protocol tag `exp-003-protocol-v0.1`
- Plan freeze commit: `906033a6d50fea97b7a2ff715d88d5f2ea0ddd61`
- Derivation anchor: `4cc8afcb262495e5580fd4b50f847c02d16ac397|exp-003-protocol-v0.1|GATE_3M_PLAN_v0.1`
- HEAD at audit time: `b9353fc6f73a866dc67ee5d46b9171c3729a722c`
- Frozen runtime drift: none
- Expected run class: `gate_3m_real_model`; provider `openai`; model `gpt-5.6-sol`; effort `medium`; paired; reliability `0.7`

## Corpus shape

| Set | Topology | Rounds | Probe | Manifest sha256 | Planned | Complete | Calls/world | Events/world | Actual calls | Tokens |
|---|---|---:|---|---|---:|---:|---:|---:|---:|---:|
| `ring_set_001_openai` | ring | 4 | off | `be2c432ba80a…` | 12 | 12 | 25 | 30 | 300 | 100289 |
| `solo_set_001_openai` | solo | 12 | off | `8734e4957c77…` | 12 | 12 | 25 | 28 | 300 | 95161 |
| `dyad_set_001_openai` | dyad | 6 | off | `928fdff4b069…` | 12 | 12 | 25 | 29 | 300 | 99476 |
| `bounce_set_001_openai` | bounce | 3 | off | `6f85482ac87c…` | 12 | 12 | 25 | 31 | 300 | 100529 |

Totals: planned 48, complete 48, actual provider calls 1200, tokens 395455, technical failure records 1.

## Technical failures (preserved, excluded from scientific N)

| Set | World | Attempt | Exception | Message | Timestamp |
|---|---|---|---|---|---|
| `ring_set_001` | `E3_G3M_RING001_seed_1146035841` | attempt_001 | `OpenAIAdapterError` | OPENAI_API_KEY is required for the OpenAI adapter | 2026-11-26T23:28:36.677229+00:00 |

## Mechanical verification

- Archived worlds equal the manifest's worlds for every set: PASS
- Exactly one complete attempt per world: PASS
- Raw file SHA-256 hashes match archive records: PASS
- Run class, provider, model, effort, probe, topology, root mode, rounds, call count, fallbacks, frozen runtime, plan freeze commit, manifest hash, seed and cell per attempt: PASS
- Event structure (count, three conditions, max depth, root set, served model on every event, no fallback-served event): PASS
- Frozen runtime drift: none

## Per-world raw hashes

### `ring_set_001_openai`

| Order | World | Cell | Attempts | Complete | events.jsonl | summary.csv | run_metadata.json |
|---:|---|---|---|---|---|---|---|
| 1 | `E3_G3M_RING001_seed_1146035841` | B/B | attempt_001, attempt_002 | attempt_002 | `1820f1eabeb3` | `a30a4b5a59ff` | `c1b87e5cd89e` |
| 2 | `E3_G3M_RING001_seed_1265697921` | B/B | attempt_001 | attempt_001 | `2f3955435df2` | `b6f91f9d56f9` | `2a295dfdd718` |
| 3 | `E3_G3M_RING001_seed_154869395` | B/B | attempt_001 | attempt_001 | `afa0664fdab4` | `4c539e27ae33` | `e6a970dcddbf` |
| 4 | `E3_G3M_RING001_seed_1280872600` | B/B | attempt_001 | attempt_001 | `28f767cf9eba` | `18e8e3d038ef` | `1b1ce444061f` |
| 5 | `E3_G3M_RING001_seed_1117385864` | B/A | attempt_001 | attempt_001 | `dfacae6c0d36` | `c2d29f5a1295` | `411c8e1894c4` |
| 6 | `E3_G3M_RING001_seed_1779995607` | B/A | attempt_001 | attempt_001 | `021211c58792` | `7fd3fc6f990b` | `48c07cc39d4c` |
| 7 | `E3_G3M_RING001_seed_961840741` | A/B | attempt_001 | attempt_001 | `6238c1b3c8d7` | `a8fd7ad955f4` | `ca8ab1d3d275` |
| 8 | `E3_G3M_RING001_seed_1813269025` | B/B | attempt_001 | attempt_001 | `95f7293023c0` | `77918a6f1647` | `c2fd307e3b3e` |
| 9 | `E3_G3M_RING001_seed_683505103` | A/A | attempt_001 | attempt_001 | `926897928044` | `e14a27bc1024` | `91f0b8b4e027` |
| 10 | `E3_G3M_RING001_seed_1296650177` | B/B | attempt_001 | attempt_001 | `34b499e5efdd` | `dbde20e4df92` | `e540a1dd4363` |
| 11 | `E3_G3M_RING001_seed_950201606` | A/A | attempt_001 | attempt_001 | `47ac90013c87` | `b6aad06b5c9c` | `4002ce7cb18e` |
| 12 | `E3_G3M_RING001_seed_652310877` | B/B | attempt_001 | attempt_001 | `fdbda3569eef` | `7460ace2935c` | `a8667be3c99d` |

### `solo_set_001_openai`

| Order | World | Cell | Attempts | Complete | events.jsonl | summary.csv | run_metadata.json |
|---:|---|---|---|---|---|---|---|
| 1 | `E3_G3M_SOLO001_seed_1146035841` | B/B | attempt_001 | attempt_001 | `aeee698666ae` | `3a576e7ed7a6` | `855cb960d818` |
| 2 | `E3_G3M_SOLO001_seed_1265697921` | B/B | attempt_001 | attempt_001 | `55022b095cad` | `e61e3e7479a3` | `87dee86045f6` |
| 3 | `E3_G3M_SOLO001_seed_154869395` | B/B | attempt_001 | attempt_001 | `438e7f179d8d` | `3a576e7ed7a6` | `53061dabff81` |
| 4 | `E3_G3M_SOLO001_seed_1280872600` | B/B | attempt_001 | attempt_001 | `1fdb1383bb47` | `3a576e7ed7a6` | `546489514fe0` |
| 5 | `E3_G3M_SOLO001_seed_1117385864` | B/A | attempt_001 | attempt_001 | `6aa763476b09` | `b7f47fe49d8c` | `4b438d79f6da` |
| 6 | `E3_G3M_SOLO001_seed_1779995607` | B/A | attempt_001 | attempt_001 | `6a03ead9fe3b` | `b7f47fe49d8c` | `fd96dc96363c` |
| 7 | `E3_G3M_SOLO001_seed_961840741` | A/B | attempt_001 | attempt_001 | `0fdd830c68c1` | `4672743ddba5` | `596b6ab2f99a` |
| 8 | `E3_G3M_SOLO001_seed_1813269025` | B/B | attempt_001 | attempt_001 | `610bd53caffe` | `3a576e7ed7a6` | `c18b48ea9091` |
| 9 | `E3_G3M_SOLO001_seed_683505103` | A/A | attempt_001 | attempt_001 | `1bb471aa12b5` | `b90ae11b261e` | `cf303901c854` |
| 10 | `E3_G3M_SOLO001_seed_1296650177` | B/B | attempt_001 | attempt_001 | `b8528ffb2042` | `3a576e7ed7a6` | `7acd2eeabfea` |
| 11 | `E3_G3M_SOLO001_seed_950201606` | A/A | attempt_001 | attempt_001 | `c98df3e8e08b` | `4ac06ae1bf2e` | `7f4aa215cdcd` |
| 12 | `E3_G3M_SOLO001_seed_652310877` | B/B | attempt_001 | attempt_001 | `3da6e0f0090c` | `3fb88731492f` | `db90b9f2b983` |

### `dyad_set_001_openai`

| Order | World | Cell | Attempts | Complete | events.jsonl | summary.csv | run_metadata.json |
|---:|---|---|---|---|---|---|---|
| 1 | `E3_G3M_DYAD001_seed_1146035841` | B/B | attempt_001 | attempt_001 | `b23e5b162e7e` | `4404e1d4f819` | `9df0e59cafef` |
| 2 | `E3_G3M_DYAD001_seed_1265697921` | B/B | attempt_001 | attempt_001 | `55e340a93615` | `2d9d303967bf` | `a20b12f2afff` |
| 3 | `E3_G3M_DYAD001_seed_154869395` | B/B | attempt_001 | attempt_001 | `f5662fded101` | `6c1d1b83cebc` | `b07f414faa6f` |
| 4 | `E3_G3M_DYAD001_seed_1280872600` | B/B | attempt_001 | attempt_001 | `095e8c33034e` | `a2032673f82b` | `48255475529b` |
| 5 | `E3_G3M_DYAD001_seed_1117385864` | B/A | attempt_001 | attempt_001 | `23d0b38a9b1b` | `fd615c030301` | `c5122fc5622d` |
| 6 | `E3_G3M_DYAD001_seed_1779995607` | B/A | attempt_001 | attempt_001 | `8ec932860818` | `30759fdab6a4` | `3811ace318b3` |
| 7 | `E3_G3M_DYAD001_seed_961840741` | A/B | attempt_001 | attempt_001 | `efc97a0abcce` | `71393fdd3b7f` | `3d2b5b9b269e` |
| 8 | `E3_G3M_DYAD001_seed_1813269025` | B/B | attempt_001 | attempt_001 | `ae827279421e` | `c6ff47320def` | `3325240aa11b` |
| 9 | `E3_G3M_DYAD001_seed_683505103` | A/A | attempt_001 | attempt_001 | `46cfc4e8fbd1` | `44e1aa182396` | `9753e98aed38` |
| 10 | `E3_G3M_DYAD001_seed_1296650177` | B/B | attempt_001 | attempt_001 | `a00bc2d9babf` | `0bd94ac43b4b` | `fd22c3751a4c` |
| 11 | `E3_G3M_DYAD001_seed_950201606` | A/A | attempt_001 | attempt_001 | `2e87b4f98656` | `38bd323cb2da` | `38c867c1406a` |
| 12 | `E3_G3M_DYAD001_seed_652310877` | B/B | attempt_001 | attempt_001 | `81786cb58931` | `923cc78ace65` | `d5052cdb8362` |

### `bounce_set_001_openai`

| Order | World | Cell | Attempts | Complete | events.jsonl | summary.csv | run_metadata.json |
|---:|---|---|---|---|---|---|---|
| 1 | `E3_G3M_BOUNCE001_seed_1146035841` | B/B | attempt_001 | attempt_001 | `8a1c83619238` | `d7cfb23d7d99` | `b7e055c82538` |
| 2 | `E3_G3M_BOUNCE001_seed_1265697921` | B/B | attempt_001 | attempt_001 | `8530fc2148eb` | `05bcc10c38ec` | `8caecb836037` |
| 3 | `E3_G3M_BOUNCE001_seed_154869395` | B/B | attempt_001 | attempt_001 | `c3e4b69f0542` | `9abc9907a277` | `a6adc0941e83` |
| 4 | `E3_G3M_BOUNCE001_seed_1280872600` | B/B | attempt_001 | attempt_001 | `604cb923ed34` | `8569bee7dd5d` | `c23f92a4233a` |
| 5 | `E3_G3M_BOUNCE001_seed_1117385864` | B/A | attempt_001 | attempt_001 | `381ae66e1782` | `646e3d31c635` | `894c486d37d0` |
| 6 | `E3_G3M_BOUNCE001_seed_1779995607` | B/A | attempt_001 | attempt_001 | `c6f2969700dc` | `6fe59853ea2a` | `d81d49e2e837` |
| 7 | `E3_G3M_BOUNCE001_seed_961840741` | A/B | attempt_001 | attempt_001 | `fca73c1681c7` | `edab055ada5a` | `17f8557386fb` |
| 8 | `E3_G3M_BOUNCE001_seed_1813269025` | B/B | attempt_001 | attempt_001 | `d97ad61441b3` | `04cf7b5508cc` | `f2efa0ceb5d1` |
| 9 | `E3_G3M_BOUNCE001_seed_683505103` | A/A | attempt_001 | attempt_001 | `d7dec04196e4` | `7a20d9b598ed` | `a7af57c97cb6` |
| 10 | `E3_G3M_BOUNCE001_seed_1296650177` | B/B | attempt_001 | attempt_001 | `69583a54e8b0` | `4a76b5cc80f7` | `09018ffedbbd` |
| 11 | `E3_G3M_BOUNCE001_seed_950201606` | A/A | attempt_001 | attempt_001 | `be0227af3c62` | `a02d4074437c` | `1edd9f2d547d` |
| 12 | `E3_G3M_BOUNCE001_seed_652310877` | B/B | attempt_001 | attempt_001 | `9a6d8d6422aa` | `72367a111e7b` | `3fbac72ae3ac` |

## Scientific boundary

No answer, confidence, P(A), Brier, message, provenance mark, excess, FIS, DSCD, FREE/LINEAGE comparison or any other outcome was read, computed or reported. This audit establishes that data collection for the stage is complete and technically sound. It is not an interpretation.

## Replication start condition

A PASS here means this stage's data collection is complete. Under the frozen plan, the replication stage (Set 002) starts after Set 001 passes this audit and before any primary-outcome audit of Set 001, so that Set 002 runs regardless of what Set 001 shows. Gate closure requires both stages.
