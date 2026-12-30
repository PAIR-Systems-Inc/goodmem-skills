# GoodMem agent skills

Search documents with citations, compare retrieval pipelines and estimate the cost of tuning an embedder. Google Antigravity can install both skills together. Other [Agent Skills](https://agentskills.io/specification) clients can install either skill independently.

## Install

For Claude Code, Codex, OpenCode and other compatible agents, run this in your project:

```sh
npx -y skills add PAIR-Systems-Inc/goodmem-skills -y
```

It installs both skills for every agent it detects and asks no questions. Check that `.agents/skills/goodmem-instance/SKILL.md` and `.agents/skills/goodmem-cloud/SKILL.md` exist, then start a fresh session. To install one skill, see [Other agents](#other-agents).

## Google Antigravity

You need [Antigravity](https://antigravity.google/docs/plugins/) with the `agy plugin` command and the [GoodMem CLI](https://goodmem.ai/quick-start) on your terminal's PATH. For document search, use an existing GoodMem instance and a profile with read access. For tuning estimates, use a GoodMem Cloud workspace with a running instance and indexed documents. The examples use a POSIX shell. The plan recipes also use `jq`.

Check `goodmem version`. For Cloud tasks, check `goodmem cloud --help` too. If you need the CLI, review the installer and run this in your terminal on Linux, macOS or WSL. The flag installs only the CLI.

```sh
curl -fsSL https://get.goodmem.ai | bash -s -- --cli-only
```

### Install both skills

```sh
agy plugin install https://github.com/PAIR-Systems-Inc/goodmem-skills
agy plugin list --json
```

Look for an enabled `goodmem` plugin with `goodmem-instance` and `goodmem-cloud`. Start a fresh session. To pin a version, extract the plugin ZIP from [Releases](https://github.com/PAIR-Systems-Inc/goodmem-skills/releases) into a new folder and run `agy plugin install /path/to/extracted-folder` where that folder contains `plugin.json`. Reinstall to upgrade. Remove it with `agy plugin uninstall goodmem`. Your GoodMem profiles and Cloud resources stay in place.

### Choose a connection

- **Existing instance** — Run `goodmem profile list`, then `GOODMEM_PROFILE=my-profile goodmem space list` with your profile name. Self-hosted search works without Cloud sign-in.
- **GoodMem Cloud** — Check `goodmem cloud context show` and `goodmem cloud auth whoami`. If necessary, run `goodmem cloud auth login` privately in your terminal. Use `--device` on a headless machine. Never paste codes or keys into chat. Specify the workspace and instance when asking for a plan.
- **Search a hosted instance** — Cloud sign-in and instance profiles are separate. To save an instance key, follow [Connect a hosted instance](skills/goodmem-cloud/SKILL.md#connect-a-hosted-instance-to-the-core-cli) with an unused profile name. If access fails, check the selected profile, permissions and any server or key overrides before retrying. No gateway is required.

### Try a question and a cost estimate

> In my Product support space, how do I export a report in version 2.0? Cite the manual and page. Check whether this hosted space has enough search history to tune its embedder. Estimate the cost and stop before starting a job.

Expect a supported answer or a clear evidence gap, then a separate assessment of passage count and test-query coverage. The agent should distinguish real searches from generated queries, explain blockers and report the planner's cost range when available. It should stop at `goodmem cloud fine-tune plan`.

| Try asking | Expected stopping point |
| --- | --- |
| “Compare the finalists in my last optimizer run against the baseline.” | Read the existing report. Explain held-out results and uncertainty. |
| “Preview an experiment with a second embedder.” | Show the optimizer plan and likely costs. Leave the current pipeline in place. |
| “Add just manual-2.0.pdf to Product support and verify the answer.” | Confirm the file and destination, check processing and cite the new memory or explain the failure. |

### Data and costs

Installation adds instructions, examples and an optional local CSV helper. It runs no setup hook and sends no project content to GoodMem. When you ask for a search, the selected instance receives the query. Uploads send the selected content. Configured model providers may process either, and the agent can see command results. Cloud plans send the selected resource IDs and spec, including any example questions, to GoodMem Cloud.

Model calls, running infrastructure, optimization and training can incur charges. The skills direct the agent to ask separately before changing logging, provisioning, starting jobs or deleting data. These instructions guide the agent. Use service permissions, read-only credentials and spending limits to enforce access and cost controls.

For help, [open an issue](https://github.com/PAIR-Systems-Inc/goodmem-skills/issues) with versions and redacted errors. To build the package locally, run `python3 tools/package_antigravity.py ../dist` from a checkout with `agy` on your PATH.

## Other agents

For Claude Code, Codex, OpenCode and other compatible agents, run either command in your project. Neither asks any questions.

| Skill | Install |
| --- | --- |
| [Use a GoodMem instance](skills/goodmem-instance/SKILL.md) to search memory spaces, ingest documents, or write an SDK integration | `npx -y skills add PAIR-Systems-Inc/goodmem-skills --skill goodmem-instance -y` |
| [Manage GoodMem Cloud](skills/goodmem-cloud/SKILL.md) to provision instances, inspect billing, run tuning jobs, or download models | `npx -y skills add PAIR-Systems-Inc/goodmem-skills --skill goodmem-cloud -y` |

The default install applies to the current project. Add `-g` for an installation across projects. To pin a version, append a [release tag](https://github.com/PAIR-Systems-Inc/goodmem-skills/releases) to the repository name.

Worked examples cover [loading data and verifying a cited answer](skills/goodmem-instance/references/load-and-query.md), [comparing retrieval pipelines](skills/goodmem-cloud/references/compare-pipelines.md), and [checking fine-tuning readiness, evaluating a run and downloading its model](skills/goodmem-cloud/references/fine-tune.md).

## Connect live tools

The instance skill works with a configured core CLI, SDK, or MCP connection. To search and cite existing documents with a read-only key, connect to the [built-in Server MCP](https://docs.goodmem.ai/docs/reference/mcp/). Codex users can connect to a managed instance through the [GoodMem Codex plugin](https://docs.goodmem.ai/docs/integrations/coding-agents/codex/).

For Claude Code, PAIR's marketplace distributes the plugin with both the direct instance connection and the hosted Cloud gateway. Run these inside Claude Code:

```text
/plugin marketplace add PAIR-Systems-Inc/goodmem-claude-code-plugin
/plugin install goodmem@goodmem-plugins
```

For a managed instance, select `goodmem-gateway` in `/mcp` and choose **Authenticate**. For a direct connection, configure the instance URL and API key in the environment before launching Claude Code. [PAIR plugin connection guide](https://github.com/PAIR-Systems-Inc/goodmem-claude-code-plugin#connecting)

For Cloud workspace management, install the GoodMem CLI and sign in with `goodmem cloud auth login`. [GoodMem Quick Start](https://goodmem.ai/quick-start)
