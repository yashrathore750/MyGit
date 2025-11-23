import hashlib
import json
from pathlib import Path

from compression import zlib


def get_my_git_root():
    """Find the root .mygit directory by searching parent directories."""
    current_dir = Path.cwd()
    while current_dir != current_dir.parent:
        my_git_dir = current_dir / ".mygit"
        if my_git_dir.is_dir():
            return my_git_dir
        current_dir = current_dir.parent
    return None

def hash_object(data, obj_type="blob"):
    """Compute SHA-1 hash of the object and store it in the objects directory."""
    my_git_root = get_my_git_root()
    if not my_git_root:
        raise IOError("Not a mygit repository (or any of the parent directories).")

    obj_data = obj_type.encode() + b'\0' + data
    sha1 = hashlib.sha1(obj_data).hexdigest()
    obj_path = my_git_root / "objects" / sha1[:2] / sha1[2:]

    if not obj_path.exists():
        obj_path.parent.mkdir(parents=True, exist_ok=True)
        # Use zlib for compression , similar to git
        compressed_data = zlib.compress(obj_data)
        obj_path.write_bytes(compressed_data)
    
    return sha1

def read_object(sha1):
    """Read an object from the objects store by its hash."""
    my_git_root = get_my_git_root()
    if not my_git_root:
        raise IOError("Not a mygit repository (or any of the parent directories).")
    
    obj_path = my_git_root / "objects" / sha1[:2] / sha1[2:]
    if not obj_path.exists():
        return None, None
    
    compressed_data = obj_path.read_bytes()
    decompressed_data = zlib.decompress(compressed_data)

    # Find the first null byte to separate type from content
    null_index = decompressed_data.find(b'\0')
    obj_type = decompressed_data[:null_index].decode()
    content = decompressed_data[null_index + 1:]

    return obj_type, content

def get_index():
    """Read the index files"""
    my_git_root = get_my_git_root()
    index_path = my_git_root / "index"
    if not index_path.exists():
        return {}
    return json.loads(index_path.read_text())

def write_index(index):
    """Write changes to the index file."""
    my_git_root = get_my_git_root()
    index_path = my_git_root / "index"
    index_path.write_text(json.dumps(index, indent=2))

def get_head_commit():
    """Get the hash of the commit pointed to by HEAD."""
    my_git_root = get_my_git_root()
    head_path = my_git_root / "HEAD"
    
    if not head_path.exists():
        return None
    
    ref_path_str = head_path.read_text().strip().split(" ")[1] # e.g., "ref: refs/heads/main"
    ref_path = my_git_root / ref_path_str

    if not ref_path.exists():
        return None
    return ref_path.read_text().strip()