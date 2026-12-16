---
id: os.deadlock
title: Deadlock
subject: os
aliases: [process deadlock, deadly embrace]
requires: [os.process]
related: [os.semaphore, os.critical-section]
sources: [SRC_OS_001, SRC_OS_002]
artifacts:
  - file: wait-for.d2
    title: A wait-for graph with a cycle
    alt: P1 holds R1 and waits for R2, P2 holds R2 and waits for R1
    caption: Each process holds what the other needs, so neither can continue.
    semantics: >
      Process P1 holds resource R1 and requests R2. Process P2 holds R2 and
      requests R1. The requests form a cycle, so both processes wait forever.
    after: necessary-conditions
review:
  status: published
  reviewed_by: AmulyaJain2004
  reviewed_on: 2026-12-16
---

# Deadlock

:::summary
A deadlock is a set of processes in which each one is waiting for a resource
that another process in the set holds, so none of them can ever continue.
:::

## Necessary conditions {#necessary-conditions}

A deadlock can only happen when all four of these hold at the same time.
Breaking any one of them makes deadlock impossible.

### Mutual exclusion {#mutual-exclusion}

At least one resource can be held by only one process at a time.

### Hold and wait {#hold-and-wait}

A process holds at least one resource while waiting for another.

### No preemption {#no-preemption}

A resource cannot be taken away from a process; the process must release it.

### Circular wait {#circular-wait}

There is a cycle of processes, each waiting for a resource held by the next.

## Handling deadlock {#handling}

- **Prevention:** make one of the four conditions impossible. For example,
  number every resource and require processes to request them in increasing
  order, which rules out circular wait.
- **Avoidance:** before granting a request, check that the system stays in a
  safe state, one where every process can still finish in some order. The
  Banker's algorithm does this, but it needs each process's maximum demand in
  advance.
- **Detection and recovery:** let deadlocks happen, look for cycles in the
  wait-for graph from time to time, and break them by ending a process or
  taking a resource back.
- **Ignoring it:** most general-purpose systems, including Linux and Windows,
  leave deadlocks between user programs to the programmer, because the
  checks cost more than the rare deadlock.

:::example {#two-locks}
## Example: two locks taken in opposite orders

Thread A locks the accounts table, then asks for the log file. At the same
moment thread B has locked the log file and asks for the accounts table. Each
holds what the other needs. Making both threads always lock the accounts table
first removes the cycle.
:::

:::confusion
## Deadlock vs starvation {#vs-starvation}

In a deadlock, no process in the set can ever move. In starvation, the system
keeps making progress but one process is passed over again and again, for
example a low-priority job that never gets the CPU. Starvation can end on its
own; deadlock cannot.
:::
