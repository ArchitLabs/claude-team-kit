#!/bin/zsh
# Run one eval case on each model and effort you name, once
# each, with the plugin loaded and no baseline arm. Then print
# one row per pair run so far.
#
#   zsh evals/model-sweep.sh <case> <model>:<effort> ...
#
# Every pair is one real agent run on your account.
set -u
cd ${0:A:h:h}
name=$1; shift
dir=evals/results/models/$name
for pair in "$@"; do
  model=${pair%%:*}
  effort=${pair#*:}
  print "\n── $model · effort $effort"
  CLAUDE_CODE_EFFORT_LEVEL=$effort \
    claude plugin eval . --case $name \
      --model $model --runs 1 --ablation none \
      --scaffold --trust-plugin --no-publish \
      --output-dir $dir/$model@$effort
done
print
python3 evals/model_table.py $dir
