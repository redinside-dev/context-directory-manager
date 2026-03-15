"""CLI for context-directory-manager."""
import argparse
import os
import sys
from .batch_runner import BatchRunner


def main():
    parser = argparse.ArgumentParser(description="Batch-add files to OpenViking directories")
    parser.add_argument("target_dir", help="Target OpenViking directory scope")
    parser.add_argument("globs", nargs="+", help="File globs to add (e.g., *.md)")
    parser.add_argument("--metadata", "-m", default="{}", help="JSON metadata for files")
    parser.add_argument("--dry-run", action="store_true", help="Preview without committing")
    args = parser.parse_args()

    runner = BatchRunner(args.target_dir)
    runner.ensure_directory_locked()
    files = runner.expand_globs(args.globs)

    if args.dry_run:
        print("Dry run - files to add:")
        for f in files:
            print(f"  - {f}")
        return 0

    results = []
    for filepath in files:
        content = runner.read_file(filepath)
        name = runner.determine_semantic_name(filepath)
        metadata = runner.build_metadata(filepath, args.metadata)
        result = runner.add_resource(name, content, metadata)
        results.append(result)

    commit_result = runner.commit()
    summary = runner.emit_summary(results, commit_result)
    print(summary)

    if any(r.get("failed") for r in results):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
