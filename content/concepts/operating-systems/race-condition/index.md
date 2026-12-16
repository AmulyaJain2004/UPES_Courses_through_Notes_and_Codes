---
id: os.race-condition
title: Race condition
subject: os
aliases: [data race, race]
requires: [os.process]
sources: [SRC_OS_001, SRC_OS_002]
review:
  status: published
  reviewed_by: AmulyaJain2004
  reviewed_on: 2026-12-16
---

# Race condition

:::summary
A race condition is a bug where the result depends on the exact order in which
two threads or processes run, so the same program can give different answers
on different runs.
:::

## How it happens {#how-it-happens}

It needs three things at once:

1. Two threads (or processes) use the same data.
2. At least one of them changes it.
3. Nothing controls the order of their steps.

Statements that look like one step are often several. `count = count + 1`
becomes: load `count` into a register, add 1, store it back. The scheduler can
switch threads between any two of these.

:::example {#lost-update}
## Example: a lost update

`count` is 5 and two threads each add 1 to it.

| Step | Thread A | Thread B | `count` in memory |
|------|----------|----------|-------------------|
| 1 | load 5 | | 5 |
| 2 | | load 5 | 5 |
| 3 | add 1, store 6 | | 6 |
| 4 | | add 1, store 6 | 6 |

Both threads added 1, but `count` is 6, not 7: thread B's update overwrote
thread A's.
:::

## Why it is hard to find {#hard-to-find}

The bad interleaving may happen once in a million runs. Adding print
statements or running under a debugger changes the timing and can make the bug
disappear. Race conditions are prevented by design, not found by testing.

The fix is to make the code that uses the shared data a
[critical section](/subjects/operating-systems/critical-section/) that only one
thread can be inside at a time.
