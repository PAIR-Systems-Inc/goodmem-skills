---
name: goodmem-cloud
description: Use the goodmem cloud CLI to manage workspaces, hosted instances, billing, and retrieval logging, connect an instance to a local profile, compare retrieval pipelines, fine-tune models, read evaluation reports, and download trained weights.
---

# Manage GoodMem Cloud

Use `goodmem cloud` for hosted infrastructure and workspace operations. A request to search or save memories on an already-connected instance uses the ordinary GoodMem instance tools, even when Cloud hosts it. Signing in to the hosted MCP gateway gives the agent tools for the selected instance's memories.

## Find the target

```sh
goodmem cloud auth whoami
goodmem cloud workspace list --format json
goodmem cloud instance list --workspace "$WORKSPACE" --format json
```

If the CLI needs a login, use `goodmem cloud auth login` and let the user complete browser sign-in. For a configured automation identity, use its existing Cloud credentials. Inspect `goodmem cloud context show` when a profile, environment variable, or saved account may supply a default. Use string IDs from JSON to disambiguate names. A workspace can contain multiple instances.

## Connect a hosted instance to the core CLI

Use the selected workspace and instance IDs and a destination profile name chosen for this connection:

```sh
goodmem cloud instance connect "$INSTANCE" --workspace "$WORKSPACE" --as-profile "$PROFILE"
GOODMEM_PROFILE="$PROFILE" goodmem space list
```

The first command saves a profile with an instance credential. The second uses that credential to list memory spaces. Keep Cloud login tokens and instance API keys in their respective clients.

## Choose the operation

- **Provision**. Use the workspace catalog for available regions and sizes. Preview the chosen sizing spec with `goodmem cloud instance estimate --workspace "$WORKSPACE" --spec instance.json`. For a provisioning request, create with the agreed spec and use `goodmem cloud instance wait` on the returned instance ID. An estimate request ends with the estimate.
- **Compare existing pipelines**. Use the [optimizer recipe](references/compare-pipelines.md) to test the current embedder against an alternative or reranker on the user's corpus. For an existing run, go directly to its results.
- **Fine-tune model weights**. Start with a running GoodMem Cloud instance and one or more populated memory spaces on it. Use the [fine-tuning recipe](references/fine-tune.md) to check passage count and evaluation coverage, build a spec, preview cost, monitor training, compare with the base model and verify the download. Apply the user's budget with `--max-cost` on submission. A readiness or estimate request ends with the plan.
- **Download a tuned model**. Run `goodmem cloud tuned-model list --workspace "$WORKSPACE" --format json`. Select the row for the intended job and model slot, then pass its `artifactId` as the positional argument in `goodmem cloud tuned-model download "$ARTIFACT_ID" --workspace "$WORKSPACE" --out "$DESTINATION"`. Report the saved path and the CLI's integrity-verification result. If the installed CLI advertises a different usage, follow its local `--help`.
- **Inspect billing**. Start with `goodmem cloud billing overview --workspace "$WORKSPACE" --format json`. Use the usage and statement commands for a breakdown.

Check `goodmem version` and the installed command's `--help`. If `tuned-model` has no download subcommand or the budget flag uses cents, use the [v1.0.345 command equivalents](references/fine-tune.md#cli-compatibility). [Generated Cloud CLI reference](https://docs.goodmem.ai/docs/reference/cli/cloud/goodmem_cloud/)

## Query logging and tuning

Inspect coverage with `goodmem cloud instance retrieval-logging get "$INSTANCE" --workspace "$WORKSPACE"`. Read the plan for the actual count and source of available queries. With logging off, a fine-tune can generate queries from documents; the optimizer can use supplied or synthesized queries. Report how this affects confidence on real traffic.

A suggestion in a plan or report to enable logging does not authorize it. Treat a change in collection as a separate, explicitly authorized operation. Cloud's `enable --consent` enables instance-wide recording. Durable retrieve logs can include prompts, filters, retrieved passages, replies and caller identifiers. Before expanding collection, establish the target, purpose, authorized readers and retention. Consider caller opt-in or an expiring policy scoped to the evaluation space. Disabling blanket collection affects future matching traffic. Existing records remain subject to retention, and other policies or caller opt-ins can still record requests. [Logging controls, permissions and retention](https://docs.goodmem.ai/docs/reference/security/retrieve-memory-logging/)
