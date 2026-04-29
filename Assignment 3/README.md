# Assignment 3 — Clusters & job schedulers

## Part A — Concept questions

**1. What is an HPC cluster?**

An HPC (High-Performance Computing) cluster is a collection of computers — called nodes — connected by a fast internal network and treated as one shared system. Instead of buying a single extremely expensive machine, universities and research labs link many standard servers together, which lets them split large problems across all of them at once. The combined power is what makes it possible to run simulations or analyse datasets that would take days on a laptop.

**2. What is a login node vs a compute node?**

The login node is what you land on when you SSH into the cluster. It is a shared machine meant for light work — writing scripts, moving files, submitting jobs. You are not supposed to run anything computationally heavy there.

Compute nodes are the worker machines in the back. When a job is submitted, the scheduler picks one (or several) and runs the program there. They have the memory and CPU cores for serious workloads; the login node does not.

**3. Why are job schedulers necessary?**

Clusters are shared by many people. Without a scheduler, whoever grabbed a node first would slow things down for everyone else, and there would be no fair way to decide who gets resources or when. SLURM (and schedulers like it) takes job submissions, queues them, and allocates nodes fairly. It also enforces memory and time limits, so one runaway job cannot take down the whole system.

**4. What is "walltime"?**

Walltime is the time limit you give your job — `--time=00:10:00` means 10 minutes of real clock time. If the job has not finished by then, the scheduler kills it. A realistic walltime also helps the scheduler pack jobs more tightly, so yours might start sooner than it otherwise would.

**5. What happens if everyone ran jobs directly on login nodes?**

The login node gets overwhelmed. It is shared by every user on the cluster, so running anything heavy on it eats up CPU and memory that others need just to log in and check their files. In bad cases the node becomes unresponsive and nobody can get in at all. Every HPC system has a rule against it.

---

## Part B — SLURM job script

See [`job_script.sh`](job_script.sh) for the full script.

```bash
#!/bin/bash
#SBATCH --job-name=module3_test
#SBATCH --time=00:10:00
#SBATCH --mem=2G
#SBATCH --cpus-per-task=2
#SBATCH --output=output_%j.txt

hostname
date
```

---

## Part C — Explaining the script

**`--job-name=module3_test`**
Labels the job `module3_test` in the queue. When you run `squeue` to see what is running, this name shows up instead of just a numeric ID, which makes it much easier to spot your own job.

**`--time=00:10:00`**
Sets a 10-minute walltime limit in HH:MM:SS format. The scheduler kills the job if it runs longer. A tighter estimate can also mean a shorter wait, because the scheduler can fit the job into gaps it would otherwise skip.

**`--mem=2G`**
Reserves 2 GB of RAM on whichever node runs the job. Go over the limit and the scheduler kills it — which protects other jobs on the same node from running out of memory too.

**`--cpus-per-task=2`**
Reserves 2 CPU cores. No other jobs will be assigned those cores while this one is running. If the program uses multithreading (e.g., OpenMP), those 2 cores are what it has available.

**`--output=output_%j.txt`**
Writes stdout — and stderr by default — to a file like `output_12345.txt`, where `%j` is the job's numeric ID. Each submission gets its own file, so output from different runs does not overwrite each other.
