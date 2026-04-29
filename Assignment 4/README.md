# Assignment 4 — Reproducible Workflows

## 1. Project Description

`analysis.py` is a simple command-line Python script that takes a single integer as an argument, prints it back, and prints its square. It demonstrates how computational experiments can be parameterised at the command line so that different inputs are run with exactly the same code — no editing the script required between runs.

## 2. How to Run

Make sure Python 3 is installed, then run:

```bash
python analysis.py <number>
```

Replace `<number>` with any integer. Examples:

```bash
python analysis.py 5
python analysis.py 12
```

## 3. Results

**Run 1 — input 5:**
```
Input: 5
Squared: 25
```

**Run 2 — input 12:**
```
Input: 12
Squared: 144
```

Full output is also saved in [`results.txt`](results.txt).

## 4. Reflection

One thing I learned about reproducibility is that passing parameters through the command line (rather than hardcoding values inside the script) makes experiments far easier to reproduce and compare. Anyone can re-run the exact same script with the exact same argument and get the identical result — there is no ambiguity about what value was used. This also makes it straightforward to document runs: you just record the command you typed, and that is enough for someone else to repeat it perfectly.
