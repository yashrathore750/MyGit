# MyGit
MyGit is a command-line version control system built from scratch in Python. It is designed as an educational project to demystify the core concepts behind distributed version control systems (DVCS) like Git. By implementing the fundamental data structures and workflows, this project provides a hands-on understanding of how Git manages file history, tracks changes, and synchronizes with remote repositories.

The system is architected to mirror Git's internal model, focusing on clarity and simplicity over a feature-complete implementation.

Core Features
Repository Initialization (init): Creates the necessary .mygit directory structure, including the object store, references, and configuration files, turning a regular directory into a MyGit repository.
Staging Area (add): Adds one or more files to a staging area (the "index"). This allows users to select which changes they want to include in the next commit.
Committing Changes (commit): Creates a permanent snapshot of the staged files. Each commit is a unique, immutable object containing metadata like a commit message and a pointer to its parent commit(s).
Remote Synchronization (push & pull):
push: Transfers local commits and their associated data objects to a remote repository.
pull: Fetches data from a remote repository and merges it into the current branch. The current implementation supports a "fast-forward" merge.
Technical Implementation
MyGit is built on the same principles as Git, featuring a content-addressed file system.

Object Store (.mygit/objects/):

All data is stored as "objects" in a dedicated directory. Each object is identified by the SHA-1 hash of its content plus a small header.
Objects are compressed using zlib to save space.
There are three main object types:
Blob: Stores the raw content of a file.
Tree: Represents a directory snapshot, containing pointers (SHA-1 hashes) to the blobs and other trees within it.
Commit: Represents a point in history. It points to a single top-level tree object and contains metadata such as the parent commit's hash, author, and a commit message.
The Index (.mygit/index):

A simple JSON file that acts as the staging area. It maps file paths to the SHA-1 hash of their corresponding blob objects, representing the proposed content for the next commit.
References and HEAD (.mygit/refs/ & .mygit/HEAD):

Branches are managed as simple files in .mygit/refs/heads/ (e.g., main), which contain the SHA-1 hash of the latest commit on that branch.
The HEAD file points to the currently active branch, indicating where new commits will be added.
Remote Simulation:

To demonstrate the push and pull functionality without network complexity, a "remote" is simulated as another directory on the local filesystem. The commands work by copying object files between the local and remote .mygit directories and updating the appropriate reference files.
This project serves as an excellent tool for anyone looking to understand the powerful yet simple ideas that make modern version control possible.

1. Setup your environment
  # Create a directory for our remote and local repos
  mkdir vcs_project && cd vcs_project
  
  # Create a "remote" repository
  mkdir remote.git && cd remote.git
  python3 ../myvcs.py init
  cd ..
  
  # Create our local repository
  mkdir local_repo && cd local_repo
  python3 ../myvcs.py init

2. Make some changes
   # In local_repo
    echo "Hello World" > file1.txt
    python3 ../myvcs.py add file1.txt
    # Output: Added 'file1.txt' to index.
    
    python3 ../myvcs.py commit -m "Initial commit"
    # Output: [main 1a2b3c4] Initial commit

3. Push to remote
   # In local_repo
    python3 ../myvcs.py push
    # Output: Pushed to ../remote.git

4. Simulate another use pulling
  # Let's create another clone
  cd ..
  mkdir another_local && cd another_local
  python3 ../myvcs.py init
  
  # Pull the changes from the remote
  python3 ../myvcs.py pull
  # Output: Updated file1.txt
  #         Pulled and merged changes.
  
  # Check that the file is there
  cat file1.txt
  # Output: Hello World



