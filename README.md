# context-directory-manager

Batch-add files to OpenViking directories with deterministic naming and metadata.

## Setup

```bash
pip install -e .
```

## Usage

```bash
cdm ./my-context "*.md" --metadata '{"source": "docs"}'
```

Add files to a target OpenViking directory:

```bash
cdm targetDir "notes/*.md" "refs/*.md"
```
