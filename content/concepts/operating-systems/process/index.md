---
id: os.process
title: Process
subject: os
aliases: [task, running program]
sources: [SRC_OS_001, SRC_OS_002]
review:
  status: published
  reviewed_by: AmulyaJain2004
  reviewed_on: 2026-12-16
---

# Process

:::summary
A process is a program while it runs: the code plus everything the operating
system keeps track of to run it, such as its memory, its registers and the
files it has open.
:::

## Program vs process {#program-vs-process}

A program is a file on disk: instructions that do nothing by themselves. When
you start it, the operating system loads it into memory and starts running it.
That running instance is a process. Start the same program twice and you get
two processes from one program, each with its own memory.

## What a process owns {#what-a-process-owns}

- **An address space:** the code, the global data, a heap for memory it asks
  for while running, and a stack for function calls.
- **CPU state:** the program counter (the next instruction) and the other
  registers.
- **Operating system resources:** open files, network connections and the
  permissions of the user who started it.

The operating system stores all of this in a **process control block** (PCB),
one per process. The PCB also holds the process id and its current state.

## Process states {#states}

A process moves between a few states during its life:

| State | Meaning |
|-------|---------|
| New | Being created |
| Ready | Could run, waiting for a CPU |
| Running | Executing on a CPU |
| Waiting | Paused until something happens, such as a disk read finishing |
| Terminated | Finished; the system is cleaning up |

Only one process runs on a CPU core at a time. The scheduler picks which ready
process runs next, and the operating system switches between them quickly
enough that they all appear to run at once.

:::example {#two-terminals}
## Example: the same editor opened twice

Open a text editor twice. There is one program file but two processes. Typing
in one window does not change the other, because each process has its own
memory holding its own copy of the document.
:::

:::confusion
## Process vs thread {#vs-thread}

A thread is a sequence of execution inside a process. One process can have
several threads. They share the process's memory and open files, but each
thread has its own registers and stack. Two processes share nothing unless they
set it up on purpose.
:::
