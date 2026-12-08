# Gate notes — 0/1 Knapsack Blitz

How this entry meets the competition gate (see `competition.yaml` /
`RULES.txt` in the kit):

- **Entrypoint:** `main.py` at the repo root, run by Python 3.13,
  standard library only (`bisect`, `os`, `sys`), no network, no
  installed packages.
- **File I/O, not stdio:** the program reads the batch from
  `/input/<id>.in` (the only file in `/input`) and writes its answers
  to `/output/<id>.out`. It creates `/output` with `makedirs`
  and overwrites the file inside; it never removes `/output` itself.
  (With no `/input` present it falls back to stdin/stdout, for local
  testing only.)
- **Exactness:** every answer is the proven optimum. Per case the
  solver picks, by estimated table size, one of: all-fit sum, DP over
  capacities, DP over values, meet-in-the-middle (n ≤ 30), or the
  Pareto-frontier exact solver as a safety net. No approximation,
  no heuristic, no fractional/greedy step.
- **Bounds honoured:** items heavier than W are dropped before
  solving; value-0 items are dropped too. Cases with N = 0, W = 0,
  W = 10^18, weights up to 10^12 and values up to 10^9 are all handled.
- **Deterministic:** the same input always produces the same output
  bytes; no randomness, no time-dependent behaviour.
- **Repo size:** ~14 KB total, far under the 1 MiB cap. No data files,
  no binaries, no generated files.

Local verification (Python 3.12 here; the code uses nothing
version-specific, so it runs identically on 3.13):

- All 4 public examples match their reference outputs
  (`ex1-brief`, `ex2-brief`, `ex3-edges`, `p1-practice`).
- 300 random cases verified against brute-force subset enumeration
  (DP-by-weight, DP-by-value, meet-in-the-middle and all-fit shapes).
- Hidden-test-like shapes timed locally: 1,500 small cases 0.05 s,
  3 × 15,000 all-fit items 0.07 s, N = 20,000 / W = 4,000 (250 usable)
  0.13 s, N = 20,000 / W = 60 0.14 s, meet-in-the-middle N = 30 0.09 s,
  DP-by-value N = 500 0.10 s, N = 150 / W = 8,000 0.13 s,
  20 practice-like cases 0.10 s. (Grader machines run Python about
  4–5× slower than a fast laptop, so these leave ample margin under
  the 1–1.6 s per-case caps.)
