import argparse
import json
import os
import shutil
from pathlib import Path

from helper import get_head_commit, get_index, get_my_git_root, hash_object, read_object, write_index

def init_command(args):
    """Initialize a new repository."""
    my_git_dir = Path(".mygit")
    if my_git_dir.exists():
        print("Reinitialized existing mygit repository.")
    else:
        print("Initialized empty mygit repository.")
    
    (my_git_dir / "objects").mkdir(parents=True, exist_ok=True)
    (my_git_dir / "refs" / "heads").mkdir(parents=True, exist_ok=True)
    
    # Set up HEAD to point to the main branch
    (my_git_dir / "HEAD").write_text("ref: refs/heads/main\n")

    # Create a simple remote config
    (my_git_dir / "config").write_text(json.dumps({"remote": {"origin": {"url": "../remote.git"}}}, indent=2))
    
    print("Repository structure created.")

def add_command(args):
    """Add a file to the staging area (index)."""
    my_git_root = get_my_git_root()
    if not my_git_root:
        print("Error: Not a mygit repository (or any of the parent directories).")
        return

    index = get_index()
    for filepath_str in args.files:
        filepath = Path(filepath_str)
        if not filepath.exists():
            print(f"Error: File '{filepath}' does not exist.")
            continue
        
        # We store paths relative to the repository root
        relative_path = filepath.resolve().relative_to(my_git_root.parent)

        with open(filepath, 'rb') as f:
            content = f.read()
            sha1 = hash_object(content, "blob")
            index[str(relative_path)] = sha1
            print(f"Added '{relative_path}' to index.")
    
    write_index(index)

def commit_command(args):
    """Create a new commit from the staged files."""
    my_git_root = get_my_git_root()
    index = get_index()
    if not index:
        print("No changes to commit.")
        return
    
    # 1. Create tree object from the index
    tree_content = ""
    for path, sha1 in sorted(index.items()):
        tree_content = tree_content + f"blob {sha1} {path}\n"
    
    tree_sha1 = hash_object(tree_content.encode(), "tree")

    # 2. Create the commit object
    parent_commit = get_head_commit()
    commit_data = {
        "tree": tree_sha1,
        "parent": parent_commit,
        "message": args.message,
    }
    commit_content = json.dumps(commit_data, indent=2)
    commit_sha1 = hash_object(commit_content.encode(), "commit")

    # 3. Update the branch head (e.g., refs/heads/main)
    head_path = my_git_root / "HEAD"
    ref_path_str = head_path.read_text().strip().split(" ")[1]
    ref_path = my_git_root / ref_path_str
    ref_path.parent.mkdir(parents=True, exist_ok=True)
    ref_path.write_text(commit_sha1)

    print(f"[{commit_sha1}] {args.message}")

def push_command(args):
    """'Push' changes to a remote (a separate directory)."""
    my_git_root = get_my_git_root()
    config = json.loads((my_git_root / "config").read_text())
    remote_url = config["remote"]["origin"]["url"]
    remote_path = my_git_root.parent / remote_url

    if not (remote_path / ".mygit").exists():
        print("Error: Remote repository does not exist.")
        return

    local_commit = get_head_commit()
    if not local_commit:
        print("Nothing to push. Make a commit first.")
        return

    # Use shutil.copytree for platform-independent directory copying.
    # This is still simplified; a real git would send only necessary objects.
    shutil.copytree(my_git_root / 'objects', remote_path / '.mygit' / 'objects', dirs_exist_ok=True)
    
    # Update remote HEAD
    head_path = my_git_root / "HEAD"
    ref_path_str = head_path.read_text().strip().split(" ")[1]
    remote_ref_path = remote_path / ".mygit" / ref_path_str
    remote_ref_path.parent.mkdir(parents=True, exist_ok=True)
    remote_ref_path.write_text(local_commit)

    print(f"Pushed to {remote_url}")

def pull_command(args):
    """'Pull' changes from a remote (fetch + merge)"""
    # This is a simplified pull with a fast-forward merge
    my_git_root = get_my_git_root()
    config = json.loads((my_git_root / "config").read_text())
    remote_url = config["remote"]["origin"]["url"]
    remote_path = my_git_root.parent / remote_url

    # 1. Fetch: Copy remote objects and get remote HEAD
    shutil.copytree(remote_path / '.mygit' / 'objects', my_git_root / 'objects', dirs_exist_ok=True)
    
    head_path = my_git_root / "HEAD"
    ref_path_str = head_path.read_text().strip().split(" ")[1]
    remote_ref_path = remote_path / ".mygit" / ref_path_str
    remote_commit = remote_ref_path.read_text().strip()

    local_commit = get_head_commit()

    # 2. Merge: Check for fast-forward
    if local_commit == remote_commit:
        print("Already up to date.")
        return
    
    # In a real system, we'd walk the commit history to check if local_commit
    # is an ancestor of remote_commit. We'll simplify here.
    # For this demo, we assume any difference is fast-forwardable.
    
    # Update local HEAD to remote head
    local_ref_path = my_git_root / ref_path_str
    local_ref_path.write_text(remote_commit)

    # 3. Update working directory (checkout the new commit)
    _, tree_content_bytes = read_object(json.loads(read_object(remote_commit)[1])['tree'])
    tree_content = tree_content_bytes.decode()

    # Clear the index
    write_index({})

    # Naively update files
    for line in tree_content.strip().split("\n"):
        obj_type, sha1, filename = line.split(" ")
        _, file_content = read_object(sha1)
        (my_git_root.parent / filename).write_bytes(file_content)
        print(f"Updated {filename}")

    print("Pulled and merged changes.")
    
def main():
    parser = argparse.ArgumentParser(description="My Git-like Tool")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Init command
    parser_init = subparsers.add_parser("init", help="Initialize a new repository")
    parser_init.set_defaults(func=init_command)

    # Add command
    parser_add = subparsers.add_parser("add", help="Add file contents to the staging area")
    parser_add.add_argument("files", nargs="+", help="Files to add")
    parser_add.set_defaults(func=add_command)

    # Commit command
    parser_commit = subparsers.add_parser("commit", help="Record changes to the repository")
    parser_commit.add_argument("-m", "--message", required=True, help="Commit message")
    parser_commit.set_defaults(func=commit_command)

    # Push command
    parser_push = subparsers.add_parser("push", help="Push changes to the remote repository")
    parser_push.set_defaults(func=push_command)

    # Pull command
    parser_pull = subparsers.add_parser("pull", help="Pull changes from the remote repository")
    parser_pull.set_defaults(func=pull_command)

    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()