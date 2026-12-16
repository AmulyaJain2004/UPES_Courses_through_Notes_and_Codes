---
id: os.critical-section
title: Critical section
subject: os
aliases: [critical region]
requires: [os.race-condition]
sources: [SRC_OS_001, SRC_OS_002]
review:
  status: published
  reviewed_by: AmulyaJain2004
  reviewed_on: 2026-12-16
---

# Critical section

:::summary
A critical section is a piece of code that uses shared data, and so must never
be run by more than one thread or process at the same time.
:::

## The structure {#structure}

Every thread that uses the shared data follows the same pattern:

```text
entry section      ask for permission to enter
critical section   use the shared data
exit section       give the permission back
remainder section  everything else
```

The critical-section problem is designing the entry and exit sections.

## Requirements of a solution {#requirements}

### Mutual exclusion {#mutual-exclusion}

At most one thread is inside its critical section at any time.

### Progress {#progress}

If no thread is inside and some want to enter, one of them gets in soon. The
choice cannot be held up by threads that are not trying to enter.

### Bounded waiting {#bounded-waiting}

After a thread asks to enter, there is a limit on how many times others can
enter before it does. No thread waits forever.

## Common tools {#tools}

- **Locks (mutexes):** acquire before entering, release after leaving.
- **[Semaphores](/subjects/operating-systems/semaphore/):** counters with
  atomic wait and signal operations.
- **Hardware instructions** such as test-and-set and compare-and-swap, which
  the tools above are built on.

:::warning
## Keep it short {#keep-it-short}

While one thread is inside, every other thread that wants to enter waits. A
long critical section, especially one that waits for disk or network inside
it, makes the whole program slow.
:::

:::confusion
## Turning off interrupts is not a general solution {#interrupts}

On a single CPU, disabling interrupts stops the scheduler from switching
threads, which gives mutual exclusion. It does nothing on a multi-core
machine, where other cores keep running, and user programs are not allowed to
do it anyway.
:::
