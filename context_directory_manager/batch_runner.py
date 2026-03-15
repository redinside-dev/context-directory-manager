"""Batch runner for adding multiple files to OpenViking."""
import glob
import json
import os
import fcntl
import hashlib
from pathlib import Path
from typing import Any


class BatchRunner:
    def __init__(self, target_dir: str):
        self.target_dir = target_dir
        self.lock_file = os.path.join(target_dir, ".context-manager.lock")
        self.entries_file = os.path.join(target_dir, ".context-entries.json")
        self.entries = self._load_entries()

    def _load_entries(self) -> dict:
        if os.path.exists(self.entries_file):
            with open(self.entries_file) as f:
                return json.load(f)
        return {}

    def ensure_directory_locked(self):
        os.makedirs(self.target_dir, exist_ok=True)
        self.lock_fd = open(self.lock_file, "w")
        fcntl.flock(self.lock_fd, fcntl.LOCK_EX)

    def expand_globs(self, globs: list) -> list:
        files = []
        for g in globs:
            files.extend(glob.glob(g))
        return list(set(files))

    def read_file(self, filepath: str) -> bytes:
        with open(filepath, "rb") as f:
            return f.read()

    def determine_semantic_name(self, filepath: str) -> str:
        name = os.path.basename(filepath)
        stem, ext = os.path.splitext(name)
        return stem.replace(" ", "_").replace("-", "_")

    def build_metadata(self, filepath: str, extra_meta: str) -> dict:
        meta = json.loads(extra_meta)
        stat = os.stat(filepath)
        meta.update({
            "original_path": filepath,
            "size_bytes": stat.st_size,
            "added_by": "context-directory-manager",
        })
        return meta

    def add_resource(self, name: str, content: bytes, metadata: dict) -> dict:
        resource_path = os.path.join(self.target_dir, f"{name}.md")
        if os.path.exists(resource_path):
            return {"name": name, "status": "skipped", "reason": "exists", "failed": False}
        with open(resource_path, "wb") as f:
            f.write(content)
        self.entries[name] = {"path": resource_path, "metadata": metadata}
        return {"name": name, "status": "added", "failed": False}

    def commit(self) -> dict:
        with open(self.entries_file, "w") as f:
            json.dump(self.entries, f, indent=2)
        commit_hash = hashlib.sha1(str(self.entries).encode()).hexdigest()[:8]
        return {"commit_hash": commit_hash, "files": len(self.entries)}

    def emit_summary(self, results: list, commit_result: dict) -> str:
        lines = ["=== Batch Add Summary ===", ""]
        for r in results:
            status = r.get("status", "unknown")
            lines.append(f"  {r['name']}: {status}")
        lines.append("")
        lines.append(f"Total: {len(results)} files, Committed: {commit_result['files']}")
        lines.append(f"Commit: {commit_result['commit_hash']}")
        return "\n".join(lines)
