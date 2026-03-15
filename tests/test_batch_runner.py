"""Tests for batch_runner."""
import os
import tempfile
import shutil
from context_directory_manager.batch_runner import BatchRunner


def test_expand_globs():
    with tempfile.TemporaryDirectory() as tmpdir:
        open(os.path.join(tmpdir, "a.md"), "w").close()
        open(os.path.join(tmpdir, "b.md"), "w").close()
        runner = BatchRunner(tmpdir)
        files = runner.expand_globs([os.path.join(tmpdir, "*.md")])
        assert len(files) == 2


def test_semantic_name():
    with tempfile.TemporaryDirectory() as tmpdir:
        runner = BatchRunner(tmpdir)
        assert runner.determine_semantic_name("my file.md") == "my_file"
        assert runner.determine_semantic_name("test-case.py") == "test_case"


def test_add_resource():
    with tempfile.TemporaryDirectory() as tmpdir:
        runner = BatchRunner(tmpdir)
        result = runner.add_resource("test", b"# Hello", {"key": "val"})
        assert result["status"] == "added"
        assert os.path.exists(os.path.join(tmpdir, "test.md"))


def test_commit():
    with tempfile.TemporaryDirectory() as tmpdir:
        runner = BatchRunner(tmpdir)
        runner.add_resource("x", b"content", {})
        commit = runner.commit()
        assert "commit_hash" in commit
        assert commit["files"] == 1
