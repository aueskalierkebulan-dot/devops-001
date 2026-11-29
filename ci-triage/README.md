# CI Log Triage

A dependency-free Python CLI that turns CI logs into short, line-numbered diagnostic reports. It recognizes common test, dependency, permission, capacity, configuration, network and generic process failures. It runs locally without an API key.

## Try it

Run these commands from the `ci-triage` directory with Python 3.10 or newer. On Windows, use `py` in place of `python` if needed.

```sh
python triage.py examples/python-ci.log
python triage.py examples/python-ci.log --format json
python -m unittest -v
```

On the demo log, the specific dependency error is at line 3 and the generic exit message is at line 4. Start with the dependency manifest and runtime version. For a real run, download the failing job's log and pass its text file path to the same command.

## Use with Claude Code

Open Claude Code from this directory so it loads `CLAUDE.md`. Try this prompt:

> Run the demo and explain the first specific error using the report's line numbers. Suggest one local check and wait before editing files.

## Report behavior

Results are heuristic. Repeated excerpts within a category are collapsed, and the first 20 unique matches are shown by default. Use `--limit` to change the cap. Exit status 0 means the log was read successfully. The presence of findings does not set the exit status. A finding contains a line number, category, evidence and a suggested next check.

The CLI masks selected recognizable credential patterns in excerpts. Review any report before sharing it, since credentials and private data can appear in arbitrary formats.
