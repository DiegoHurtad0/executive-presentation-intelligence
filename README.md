# Executive Presentation Intelligence

**0.1.0 functional preview.** Build evidence-linked executive ghost decks, validate declared numbers, and render editable recommendation and comparison slides from a structured manifest. Explore the [five research-to-decision benchmarks](benchmarks/README.md) or [view all ten rendered slides](benchmarks/comparison.png). The workflow covers strategic decisions, technical updates, experiments and commercial analysis.

The [candidate-ingestion study](studies/ingestion/README.md) assesses 16 frozen model replies and records every correction. Open a common depot decision in an [editable PowerPoint](studies/ingestion/depot/release/presentation.pptx), [two-page PDF report](studies/ingestion/depot/release/report.pdf), or [interactive HTML dashboard](studies/ingestion/depot/release/dashboard.html). Two constrained replies passed on first assessment.

The [quantitative reliability study](studies/reliability/README.md) includes four editable PowerPoints and actual PDF exports. Both native engines use the same source-verified calculation records for confidence intervals, financial scenarios, titles and notes. [Nine controlled model turns](studies/reliability/evaluation/README.md) document the arithmetic and interpretation errors caught before release.

Start with [SKILL.md](SKILL.md) and the [campaign example](examples/campaign/deck.json). The [contract guide](references/contract.md) describes the manifest and validation rules. [Project state](docs/PROJECT_STATE.md) tracks coverage, release gates and the next engineering task.

The [long-form checkout study](studies/checkout/README.md) includes a nine-slide reference presentation, editable interval and sensitivity exhibits from both PowerPoint adapters, and a controlled comparison of two Codex prompts.

## Install the skill

Keep this checkout named `executive-presentation-intelligence`. From the checkout, link the canonical folder into the local host’s discovery location. Run the block for the hosts you use. Each command expects a free destination.

```sh
# Codex, Gemini CLI and supported GitHub Copilot surfaces
mkdir -p "$HOME/.agents/skills"
ln -s "$(pwd -P)" "$HOME/.agents/skills/executive-presentation-intelligence"

# Claude Code
mkdir -p "$HOME/.claude/skills"
ln -s "$(pwd -P)" "$HOME/.claude/skills/executive-presentation-intelligence"
```

Use `$executive-presentation-intelligence` in Codex or `/executive-presentation-intelligence` in Claude Code. Ask Gemini or Copilot to use the skill by name. Codex and Claude Code document local symlink support. For a Gemini or Copilot surface that requires installed files, place a snapshot of the same skill folder at its documented path, preserving its directory name and relative resources. Local project discovery succeeded in Codex and Claude Code. Two explicit Codex invocations produced valid manifests. The Claude model trial reached authentication and requires a renewed session. [Behavioral results](benchmarks/README.md#controlled-host-turns). [Codex](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills), [Claude Code](https://code.claude.com/docs/en/skills#choose-where-skills-load), [Gemini CLI](https://geminicli.com/docs/cli/skills/), [GitHub Copilot](https://docs.github.com/en/copilot/concepts/customizations/agent-skills)

Example prompt: “Build a ghost deck from these authorized experiment results for product leadership. Carry the estimand and interval into the story, and identify what finding would change the decision.”

## Run locally

The text workflow uses Markdown. The checks require Python 3.10+ and the dependencies below. Once installed, the tools run offline.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/validate_skill.py
python scripts/validate_deck.py examples/campaign/deck.json
python validate_palette.py --check-baseline
python -m unittest discover -s tests -v
```

The checked-in [Executive Blue](examples/campaign/proofs/campaign-a.png) and [Scientific Intelligence](examples/campaign/proofs/campaign-e.png) proofs render the same validated slide. [Reproduction commands](docs/RENDERING.md) include optional PNG generation and visual regression checks with local fonts.

The preview can reproduce sums, differences, ratios of sums, percentages of original totals and rate changes, check source-to-slide references, and flag inconsistent chart units or missing synthetic disclosure. Editorial review is required for free-text assertions, causal inference and caveat placement. The optional native engineering study generated editable PowerPoint and PDF examples from five fixed fixtures. A separate manifest-driven adapter implements the [two decision layouts](references/native-layouts.md). Desktop PowerPoint compatibility and broader layout coverage remain open. [Native study and downloads](docs/NATIVE_RENDER_STUDY.md) The [research baseline](Phase_1_Consulting_Grade_Research.md) and [Phase 1B findings](research/phase-1b.md) remain provisional. License terms are in [LICENSE](LICENSE).
