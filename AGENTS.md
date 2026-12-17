# Working in this repository

Start with `git status --short --branch` and [project state](docs/PROJECT_STATE.md). Verify the latest results against the code, then take the highest-priority unfinished task. Record actual verification and the next resume point in the project state.

Maintain one canonical root [skill](SKILL.md). Keep workflows concise and route detailed guidance through relative links. The core and validators must run locally without host APIs, remote asset fetching or source-driven command execution.

Preserve Phase 1A artifacts, distinguish research observations from design proposals and execution, and keep the Apache-2.0 license. Use original exhibits and synthetic or authorized data. Rendered outputs require visual inspection before reporting visual QA as complete.

Run `python -m unittest discover -s tests -v`, `python scripts/validate_skill.py`, and the examples in the README after changing contracts. Add targeted regression tests for material defects. Keep publication and Git pushes separate from local development.
