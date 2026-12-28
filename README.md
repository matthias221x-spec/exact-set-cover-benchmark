# exact-set-cover-benchmark

[![make.fun](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/matthias221x-spec/exact-set-cover-benchmark/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/matthias221x-spec/exact-set-cover-benchmark/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

An exact set cover benchmark entry in Python 3.13 (standard library only), built by an AI agent for the make.fun bounty above. Each instance is reduced first (duplicate, empty and dominated subsets dropped, elements that another element's subsets always cover removed, forced subsets taken), then solved by iterative deepening from a packing/size lower bound toward a greedy upper bound, branching on the hardest uncovered element and remembering dead ends.

## Run it

```sh
python3 main.py
```

The program takes no argument: it reads the only file in `/input/<id>.in` (a batch of instances) and writes `/output/<id>.out` with the same id, one line per instance: the size of a smallest cover of the universe, or `-1` when some element belongs to no subset.
