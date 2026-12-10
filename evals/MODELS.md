# When a new Claude model ships

Our evals answer one question when the model changes: does the
kit still do its job?

## What moves without a commit of ours

- Our agents and eval cases say `model: sonnet`. An alias
  points at the newest model and moves when Claude Code
  updates, so the kit can change model with no change of ours.
- CI pins full model IDs (`--model claude-sonnet-5-5`,
  `--judge-model claude-haiku-5-5`), so a model rollout is
  never mistaken for a change to the kit.

## The steps

1. Read the new model's migration guide. Sonnet 5.5's ends
   with: re-run your effort sweep, and re-baseline cost.
   Effort levels are calibrated per model.
2. Run a case on the old model and the new one, at the same
   effort:

       zsh evals/model-sweep.sh standards-review \
         claude-sonnet-5:high claude-sonnet-5-5:high

3. Sweep the effort on the new model:

       zsh evals/model-sweep.sh standards-review \
         claude-sonnet-5-5:medium

   The table at the end reads every pair run so far.
4. One run is noisy. Confirm a change at the default three
   runs (drop `--runs 1`) before you trust it.
5. Move CI's `--model` pin to the new ID in a pull request,
   and promote the commit that passed to the stable channel.

## What a pair costs

Each `model:effort` pair is one real agent run on your
account: the plugin loaded, no baseline arm
(`--ablation none`), no judge. The `COST` column is a
list-price estimate, not your bill.

Results stay in `evals/results/models/` (git-ignored).

## Sources

- https://code.claude.com/docs/en/plugin-evals
- https://code.claude.com/docs/en/model-config
- https://platform.claude.com/docs/en/models/overview
- https://platform.claude.com/docs/en/models/sonnet-5-5/migration-guide
- https://code.claude.com/docs/en/plugins/host-marketplace
