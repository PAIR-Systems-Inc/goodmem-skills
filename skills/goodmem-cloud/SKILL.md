---
name: goodmem-cloud
description: Manage GoodMem Cloud workspaces, hosted instances, billing, model tuning, and tuned-model downloads with the goodmem cloud CLI. Use when provisioning an instance or connecting it to a local profile.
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
- **Tune**. Discover source memory spaces with `goodmem cloud fine-tune spaces` and supported models with `goodmem cloud fine-tune base-models` for the selected instance. Plan with `goodmem cloud fine-tune plan --spec train.json`. Report blockers and estimated cost. When submitting a requested job, apply the user's budget with `--max-cost` and keep the returned job ID.
- **Download a tuned model**. List artifacts with `goodmem cloud tuned-model list --workspace "$WORKSPACE" --format json`. Take the job and artifact IDs from the same result. Download with `goodmem cloud tuned-model download "$JOB" --artifact "$ARTIFACT" --workspace "$WORKSPACE" --out "$DESTINATION"`. Omitting `--artifact` selects the primary artifact. Report the saved path after the command succeeds.
- **Inspect billing**. Start with `goodmem cloud billing overview --workspace "$WORKSPACE" --format json`. Use the usage and statement commands for a breakdown.

Use the installed command's `--help` for supported flags and spec examples. [Generated Cloud CLI reference](https://docs.goodmem.ai/docs/reference/cli/cloud/goodmem_cloud/)
