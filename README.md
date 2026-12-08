# 0/1 Knapsack Blitz: Fastest Solver Wins

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/ardanfthllh/knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/ardanfthllh/knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Entry for the [0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) bounty ($2) on make.fun.

## The entry

An exact 0/1 knapsack solver in Python 3.13, standard library only, no network. It reads a batch of cases — first line `T`, then per case `N W` followed by `N` lines of `weight value` — and writes one line per case with the maximum achievable total value. Every answer is the exact optimum; nothing is approximated.

The solver picks the fastest exact method per case, because no single method is fast for every shape of case:

| Method | When it is picked |
| --- | --- |
| Sum everything | Total usable weight fits in the capacity |
| DP over capacities | `n × W` is the smaller table (≤ 2,000,000 cells) |
| DP over values | `n × total value` is the smaller table (≤ 2,000,000 cells) |
| Meet in the middle | `n ≤ 30` and `2^(n/2)` beats both DP tables |
| Pareto frontier | Safety net, if a case meets none of the bounds above |

Both DPs update their table with one list comprehension per item, reading only the previous state, so each item is used at most once and the inner loop runs at C speed. Items heavier than the capacity are dropped before solving, and items of value 0 are dropped too — neither can ever improve an answer.

## Running it

The grader mounts the batch at `/input/<id>.in` and reads the answers from `/output/<id>.out`. Locally, with no `/input` directory, it reads stdin and writes stdout:

```bash
printf '1\n3 10\n5 10\n4 40\n6 30\n' | python3 main.py
# 70
```

## License

MIT — see [LICENSE](LICENSE).
