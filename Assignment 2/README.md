# Assignment 2 — Remote Computing & SSH

## Part A — Concept Check

**1. What is SSH and why is it used instead of telnet?**

SSH (Secure Shell) is a network protocol that lets you log into and control a remote computer over a network connection. It encrypts all data sent between your machine and the remote server, including your password and any commands you type. Telnet sends everything as plain text, meaning anyone monitoring the network can read your password and session data. SSH replaced telnet because encryption makes remote access safe to use over the internet.

**2. What is a remote server?**

A remote server is a computer located somewhere other than where you are physically sitting, which you access over a network (like the internet or a university network). It runs continuously and can accept connections from authorized users. Remote servers are used to run computationally intensive programs, store large datasets, or provide shared computing resources that would be too expensive for a single user to own.

**3. What does `ssh user@host` mean?**

This command opens an SSH connection to the machine identified by `host` (a domain name or IP address) and logs in as the account named `user`. For example, `ssh demo@test.rebex.net` connects to the server `test.rebex.net` and authenticates as the user `demo`. After authentication, you get an interactive shell on that remote machine.

**4. What does SCP do?**

SCP (Secure Copy Protocol) copies files between your local machine and a remote server over an SSH connection. It uses the same encryption as SSH, so the file transfer is secure. For example, `scp myfile.txt user@host:/remote/path/` copies a local file to the remote server, and `scp user@host:/remote/file.txt .` downloads a file from the server to your current directory.

---

## Part B — SSH Practice

Connected to the public test SSH server:

```
ssh demo@test.rebex.net
Password: password
```

### Commands and Output

```
$ pwd
/

$ ls
pub
readme.txt

$ hostname
test

$ whoami
demo
```

### Observations

- `pwd` shows the current working directory on the remote server (`/` — the root of the file system).
- `ls` lists the files available in that directory: a `pub` folder and a `readme.txt` file.
- `hostname` returns the name of the remote machine (`test`), confirming we are on a different computer than our local one.
- `whoami` confirms the account we are logged in as (`demo`).
