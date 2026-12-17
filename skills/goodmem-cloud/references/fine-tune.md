# Plan, run and evaluate a fine-tune

For an existing run, start at **Read the report**. For a new run, select the workspace and instance first. The source must be a hosted instance with indexed material in one or more selected spaces. Files on a laptop and memories on another instance are outside that selection.

## Check the source

For a readiness or cost question, keep the instance and data unchanged. If a paused instance, missing space or access restriction prevents the check, explain the blocker and stop. The recovery steps below require separate approval.

```sh
goodmem cloud instance list --workspace "$WORKSPACE"
goodmem cloud fine-tune spaces --workspace "$WORKSPACE" --instance "$INSTANCE"
goodmem cloud fine-tune base-models --workspace "$WORKSPACE"
goodmem cloud instance retrieval-logging get "$INSTANCE" --workspace "$WORKSPACE"
```

If the instance is paused, the space list can be empty even though data exists. When the task requires waking it, use `goodmem cloud tuning wake "$INSTANCE" --workspace "$WORKSPACE"` and `goodmem cloud instance wait "$INSTANCE" --for active --workspace "$WORKSPACE"`, then list again. If the workspace has no instance, use the provisioning workflow in the main skill. If the target space is empty, connect a profile, select or create a space with a working embedder, ingest the intended corpus, wait for processing, and verify a cited retrieval. If installed, use the corpus recipe in the `goodmem-instance` skill. [Ingestion guide](https://docs.goodmem.ai/docs/how-to/optimize-document-ingestion/)

## Build and read the plan

For this example set `SPACE_ID` to the populated space UUID, `BASE_MODEL` to an available embedding model ID from the catalog and `RUN_NAME` to a distinctive name for this experiment. In a fresh working directory, generate a version 1 spec with `jq`. For multiple spaces on this instance, include each UUID in the `spaces` array. For a reranker job, use the `reranker` target and a reranker base model.

```sh
jq -n --arg instance "$INSTANCE" --arg space "$SPACE_ID" --arg model "$BASE_MODEL" --arg name "${RUN_NAME:?set RUN_NAME}" \
  '{schemaVersion:1, name:$name, instance:$instance, spaces:[$space],
    targets:{embedder:{baseModelId:$model}}}' > train.json
goodmem cloud fine-tune plan --workspace "$WORKSPACE" --spec train.json --format json
```

A blocked plan can return a nonzero exit status **and** a JSON report on standard output. Inspect that report for blockers before stopping. If no report is available, explain the CLI error. Never infer a zero cost from a failed request or a null price.

Read `passageCount`, `blockers`, `realQueries`, `testSet`, `warnings` and `total`. Answer two questions separately.

- **Can training run?** The current planner requires at least 100 eligible passages across the selected spaces. Use the plan's count and reported minimum. A file can yield several passages or none. If blocked, inspect extraction and add useful source coverage before replanning.
- **Can the test support a recommendation?** Check the number and origin of test queries. For example, 42 documents yielding 111 passages supported training, but produced only 22 written test queries with logging off. That run needed at least 50 for a recommendation. Report this limitation before a paid run. More representative material can improve coverage. Enabling logging only collects future searches. Changing it requires separate authorization as described in the main skill.

Separate observed searches from synthetic queries generated from the corpus. Identify the source of relevance labels when reported. A logged search alone does not establish relevance. If the planner omits a count, label source or price, report it as unknown. Report the time and cost range and distinguish the estimate from the job's spending cap. **Stop here for readiness and estimate requests**, including blocked plans. Leave logging unchanged.

## Submit and monitor a requested run

Get explicit approval for the reviewed spec and a USD limit before submission. Replan and reconfirm if the spec changes. Set `MAX_COST_USD` to the approved limit for this run. Capture the returned job ID as `JOB`. If submission is interrupted, check `fine-tune list` for the intended job before resubmitting.

```sh
goodmem cloud fine-tune create --workspace "$WORKSPACE" --spec train.json --max-cost "$MAX_COST_USD"
```

```sh
goodmem cloud fine-tune watch "$JOB" --workspace "$WORKSPACE"
goodmem cloud fine-tune steps "$JOB" --workspace "$WORKSPACE"
```

On failure, inspect the stage, its attempts and charge before considering a retry. Retrying may incur further charges.

## Read the report and get the model

```sh
goodmem cloud fine-tune list --workspace "$WORKSPACE"
goodmem cloud fine-tune report "$JOB" --workspace "$WORKSPACE" --format json
goodmem cloud fine-tune get "$JOB" --workspace "$WORKSPACE"
goodmem cloud tuned-model list --workspace "$WORKSPACE" --format json
```

Compare base and tuned nDCG@10, recall and the paired difference interval in `vsBaseline`. Report the query source, sample size, evidence verdict and whether the charge is final. A positive change on a small written test set can warrant more testing while still leaving the base model in use. A successful job with insufficient evidence can still produce downloadable weights.

Select `artifactId` from the row matching `jobId` and the desired `slot` (embedder or reranker). Pass that artifact ID to the download command and choose a new local output path.

```sh
goodmem cloud tuned-model download "$ARTIFACT_ID" --workspace "$WORKSPACE" --out "$DESTINATION"
```

Report the archive path, byte count and whether the CLI verified the digest against Cloud. For a requested usability check, inspect the archive and load the model locally using its bundled tokenizer and serving metadata. Test a known query against a relevant and an unrelated passage. Deploy only when hosting is part of the request.
