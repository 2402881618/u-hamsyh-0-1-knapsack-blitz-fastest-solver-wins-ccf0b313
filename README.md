[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=makefun)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/2402881618/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=makefun)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/2402881618/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=makefun)

# 0/1 Knapsack Blitz — exact solver, fastest method wins

An exact 0/1 knapsack solver in Python 3.13 (standard library only, no
network). It reads a batch of cases from `/input/<id>.in` and writes one
maximum total value per case to `/output/<id>.out`.

[View this bounty on make.fun](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=makefun)

## How it works

Every case is guaranteed to meet at least one of four bounds, and the
solver picks the cheapest exact method for each case:

- **All fit** — if the usable items' total weight is at most `W`, the
  answer is their total value (a single pass, no DP).
- **Pareto frontier** — a sorted list of non-dominated (weight, value)
  pairs, built item by item. On the random data these tests use it stays
  tiny and is far faster than a DP. It is guarded: if it grows past 2048
  pairs the solver falls back to the capacity DP below.
- **DP over capacities** — `dp[c]` = best value with weight at most `c`,
  written with list comprehensions, used when `n * (W + 1)` is small.
- **DP over values** — `dp[x]` = least weight reaching value exactly `x`,
  used when `n * (total value + 1)` is small (for example 500 items with
  values 1–4).
- **Meet in the middle** — for `n <= 30`, enumerating both halves with
  Pareto pruning while enumerating, then binary search.

Before dispatch, unusable items (weight above `W`) and zero-value items
are dropped, and for each weight only the best `W // w` items are kept —
no feasible solution can take more of one weight than that.

Input is parsed in one pass (`map(int, data.split())`). Edge cases are
handled: `N = 0`, `W = 0`, every item too heavy, exact fits, zero values,
duplicate items, `W = 10^18` with everything fitting.

## Local check

```sh
mkdir -p /input /output
cp <case>.in /input/
python3 main.py
cat /output/<case>.out
```

The four public examples in the kit all pass, as do brute-force fuzz
checks on small random cases and stress inputs shaped like the hidden
tests (1500 tiny cases, 15000-item all-fit batches, N = 20000 with
W = 60 and with W = 4000, meet-in-the-middle n = 26/28/30, N = 150 with
W = 8000, N = 500 with values 1–4).
