---
id: os.semaphore
title: Semaphore
subject: os
aliases: [counting semaphore, binary semaphore]
requires: [os.critical-section]
sources: [SRC_OS_001, SRC_OS_002, SRC_OS_003]
artifacts:
  - file: semaphore_mutex.c
    title: A binary semaphore protecting a shared counter (POSIX)
    after: binary-and-counting
review:
  status: published
  reviewed_by: AmulyaJain2004
  reviewed_on: 2026-12-16
---

# Semaphore

:::summary
A semaphore is an integer counter shared between threads, changed only by two
atomic operations: wait, which takes one unit and blocks if none is left, and
signal, which gives one unit back.
:::

## The two operations {#operations}

- **wait** (also called P or down): if the value is above 0, subtract 1 and
  continue. Otherwise block until it is above 0.
- **signal** (also called V or up): add 1, and wake one blocked thread if any
  are waiting.

The operating system makes each operation atomic, so two threads can never
both see the value 1 and both take it.

## Binary and counting semaphores {#binary-and-counting}

A **binary semaphore** starts at 1 and works as a lock: wait before the
critical section, signal after it.

A **counting semaphore** starts at N and lets up to N threads through, which
fits a pool of N identical resources such as database connections or buffer
slots.

:::example {#printers}
## Example: three printers

A lab has three printers. A semaphore starts at 3. Each job calls wait before
printing and signal after. The first three jobs go straight through; the
fourth blocks until one of them signals.
:::

:::confusion
## Semaphore vs mutex {#vs-mutex}

A mutex has an owner: the thread that locked it must unlock it. A semaphore
has no owner: any thread may signal it. That is what lets semaphores be used
for signalling between threads, such as a producer telling a consumer that an
item is ready, and also what makes a mistaken extra signal possible.
:::

:::warning
## Order matters {#order-matters}

If two threads take the same two semaphores in opposite orders, each can end
up holding one and waiting for the other forever. That is a
[deadlock](/subjects/operating-systems/deadlock/).
:::
