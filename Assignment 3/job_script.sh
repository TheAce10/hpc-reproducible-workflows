#!/bin/bash
#SBATCH --job-name=module3_test
#SBATCH --time=00:10:00
#SBATCH --mem=2G
#SBATCH --cpus-per-task=2
#SBATCH --output=output_%j.txt

hostname
date
