# Reproduce the zero-input regression

Run these commands from the repository root with PatchQuadrant installed. The XML files are included, so neither Node.js nor pytest is required to compare them.

| Input | Original | Broken fix | Correct fix |
| --- | --- | --- | --- |
| Empty string | Invalid | 10 | 10 |
| "0" | 0 | 10 | 0 |
| "42" | 42 | 42 | 42 |

## Node.js reports

```sh
patchquadrant --baseline examples/baseline.xml --replay examples/replay.xml --compat examples/compat.xml --candidate examples/candidate.xml
```

Expected **BLOCK**, exit 1. The proposed tests pass while the original zero test regresses.

```sh
patchquadrant --baseline examples/baseline.xml --replay examples/good_replay.xml --compat examples/good_compat.xml --candidate examples/good_candidate.xml --expect test empty_input --json
```

Expected **SUPPORTED**, exit 0. Try replacing `empty_input` with `another_bug` for **REVIEW**, exit 3.

## Python unittest reports

```sh
patchquadrant --baseline examples/python_baseline.xml --replay examples/python_replay.xml --compat examples/python_compat.xml --candidate examples/python_candidate.xml --json
```

Expected **BLOCK**, exit 1. The Python demonstration uses a minimal XML writer around unittest.

## Read a renamed test in the JSON report

A renamed passing test can look like a deleted check. Say the old name
`keeps_zero` becomes `zero_is_preserved`, and both pass wherever they run.
The JSON report lists the top-level `cells` in this order: `baseline`,
`replay`, `compat`, `candidate`. Each finding's four `states` entries use
that same order, so read them left to right against `cells`:

| Test name | `states` (baseline, replay, compat, candidate) | Reason |
| --- | --- | --- |
| `keeps_zero` (old name) | `pass`, `missing`, `pass`, `missing` | `lost_or_renamed_check` |
| `zero_is_preserved` (new name) | `missing`, `pass`, `missing`, `pass` | `new_test_passed_before_fix` |

The verdict is **REVIEW**, exit 3, not **BLOCK**. The old name still passes
in `compat`, so the candidate code did not break that check; it is only
absent from the candidate test list. A confirmed regression looks
different: the old name passes in `baseline` but fails in `compat`, which
gives `original_test_regressed` and **BLOCK**.

The report cannot prove the two names are the same test. A deleted check
plus an unrelated new passing test gives the same shape. Confirm the rename
in the diff, that the new test still asserts what the old one did, before
accepting it.

## Regenerate locally

Run `python examples/python_demo.py` or, with Node.js 24 available, `python examples/node_demo.py`. The XML files are synthetic and are written to the examples directory.
