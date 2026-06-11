whoami
hostname
pwd
ls
ls -lh
cd .path
cd ~
cd..
echo $Home
man ls
history


`Human genome alignment`
mobaxterm.mobatek.net
https://teams.microsoft.com/l/message/19:meeting_NmQxNjEyMGYtNjI1Zi00NTMyLWE3NmQtODM2ODE3NmQ0MWRk@thread.v2/1777825919909?context=%7B%22contextType%22%3A%22chat%22%7D

tasks on run on a server

. Linux command line https://www.youtube.com/watch?v=16d2lHc0Pe8

· HPC essentials https://youtu.be/AiTUXhmDcZO?si=gDbyvLnuZ3lwZcmf


Office hour 

https://slurm.schedmd.com/

54.158.218.86

npi - to merge partitions
memory use
ssh into particular nodes

ssh username@54.158.218.86

ssh elikem@54.158.218.86


squeue
saccount

   66 chmod go-rwx bless_hpc_key.txt 
   67  chmod go-wx bless_hpc_key.pub
   68  ssh -i bless_hpc_key.txt elikem@54.158.218.86
   69  ls -l
   70  ssh-keygen
   71  cat ~/.ssh/id_ed25519.pub
   72  ssh elikem@54.158.218.86
   73  history


   package manager https://github.com/prefix-dev/pixi

   noaa
   nasa power
   
     Setup complete!

  Dataset : /shared/scratch/group2/brain-tumor-mri
  Scratch : /shared/scratch/group2/neuroscan
  Env     : conda activate neuroscan

  Next: sbatch submit.slurm

ls /shared/scratch/GROUP_1/DATASET_1000/
Input_Parameters.xlsx  Merged_ML_Dataset.xlsx  Output_Parameters.xlsx
(base) [elikem@ip-172-31-91-207 ~]$ ls /shared/scratch/GROUP_1/nima/
assignments  gradient_boosting_model.pkl  ICESEE-Spack  model_results_backup.csv  model_results.csv  train_surrogate_model.py
(base) [elikem@ip-172-31-91-207 ~]$ exit