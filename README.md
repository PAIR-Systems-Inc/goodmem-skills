# GoodMem agent skills

Install GoodMem workflows for Claude Code, Codex, OpenCode, and other agents that support [Agent Skills](https://agentskills.io/specification). Run either command in your project and choose your agent in the installer.

| Skill | Install |
| --- | --- |
| [Use a GoodMem instance](skills/goodmem-instance/SKILL.md) to search memory spaces, ingest documents, or write an SDK integration | `npx skills add PAIR-Systems-Inc/goodmem-skills --skill goodmem-instance` |
| [Manage GoodMem Cloud](skills/goodmem-cloud/SKILL.md) to provision instances, inspect billing, run tuning jobs, or download models | `npx skills add PAIR-Systems-Inc/goodmem-skills --skill goodmem-cloud` |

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
