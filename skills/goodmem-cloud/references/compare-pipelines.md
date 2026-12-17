# Compare retrieval pipelines

Use the optimizer to evaluate registered embedders and optional rerankers on an existing corpus. It evaluates retrieval with their current weights. Fine-tuning trains new weights. For a historical run, skip directly to **Interpret the results**.

## Design a comparison

Use an active Cloud instance and populated source space. Collect the space UUID, its current embedder, a candidate embedder and a working registered judge LLM. For a reranking comparison, collect the reranker ID too. Confirm the selected corpus and questions can be processed by the chosen providers.

```sh
goodmem cloud tuning instance-models --workspace "$WORKSPACE" --instance "$INSTANCE"
goodmem cloud optimizer presets --workspace "$WORKSPACE"
```

Set `CURRENT_EMBEDDER`, `CANDIDATE_EMBEDDER` and `JUDGE_LLM` to IDs from the instance. Set `CURRENT_RERANKER` if the application uses one and `RERANKER` if testing a candidate reranker. Leave both unset for an embedder-only comparison. Replace the example questions with representative tasks for the selected corpus. Separately verify application-side metadata filtering.

```sh
jq -n --arg instance "$INSTANCE" --arg space "$SPACE_ID" \
  --arg baseline "$CURRENT_EMBEDDER" --arg other "$CANDIDATE_EMBEDDER" \
  --arg reranker "${RERANKER:-}" --arg current_rr "${CURRENT_RERANKER:-}" --arg judge "$JUDGE_LLM" \
  '{schemaVersion:1, name:"compare-corpus-search", instance:$instance, sourceSpace:$space,
    preset:"quick", embedders:[$baseline,$other], baselineEmbedder:$baseline,
    rerankers:([$current_rr,$reranker] | map(select(length > 0)) | unique),
    includeNoReranker:true, judgeLlm:$judge,
    observedQueryCount:0, queries:["How do I export a report in version 2.0?",
    "Where is export in version 1.0?"]} +
    (if $current_rr == "" then {} else {baselineReranker:$current_rr} end)' > search.json
goodmem cloud optimizer plan --workspace "$WORKSPACE" --spec search.json --format json
```

Review candidate count, effective query budget, held-out budget, estimated duration and billing. On a nonzero exit, inspect any returned JSON for blockers and stop. Cloud's CPU estimate excludes provider charges for model calls and searches through the instance. A Quick run can fill its budget with synthesized queries. With `observedQueryCount:0` this example requests no logged searches. It leaves the instance's logging policy in place.

**Stop here for a preview.** Obtain separate approval for a run with the reviewed corpus, providers and estimated charges. Set `PLAN_DIGEST` from that plan's `planDigest`. Replan and seek approval again if the digest is stale. Capture the returned job ID as `JOB` and monitor it.

```sh
goodmem cloud optimizer create --workspace "$WORKSPACE" --spec search.json --plan-digest "$PLAN_DIGEST"
```

```sh
goodmem cloud optimizer watch "$JOB" --workspace "$WORKSPACE"
```

## Interpret the results

```sh
goodmem cloud optimizer list --workspace "$WORKSPACE"
goodmem cloud optimizer get "$JOB" --workspace "$WORKSPACE"
goodmem cloud optimizer results "$JOB" --workspace "$WORKSPACE"
goodmem cloud optimizer results "$JOB" --workspace "$WORKSPACE" --format json
```

Report which candidates completed screening, which finalists were confirmed, how many held-out queries were valid, and where the queries came from. Compare the current pipeline with the held-out finalists. Use `confirmation.confirmation_mean_rank` and `confirmation.posterior_mean_ndcg` in the candidate JSON when the displayed rank is ambiguous. Candidates outside confirmation have screening evidence only.

Compare the lead with `thresholds.practical_difference_ndcg` and the reported probability of a meaningful lead. For example, held-out scores of 0.647 and 0.637 differ by about 0.010. A run with a 0.05 practical difference and 10 held-out queries can put one model first and still conclude that the comparison is inconclusive. Report that outcome and what additional queries would help. The optimizer does not change the application's retrieval settings. [Retrieval Optimizer guide](https://docs.goodmem.ai/docs/how-to/optimize-retrieval/)
