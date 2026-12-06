# GoodMem agent skills

Install GoodMem workflows for Claude Code, Codex, OpenCode, and other agents that support [Agent Skills](https://agentskills.io/specification). Run either command in your project and choose your agent in the installer.

| Skill | Install |
| --- | --- |
| [Use a GoodMem instance](skills/goodmem-instance/SKILL.md) to search memory spaces, ingest documents, or write an SDK integration | `npx skills add PAIR-Systems-Inc/goodmem-skills --skill goodmem-instance` |
| [Manage GoodMem Cloud](skills/goodmem-cloud/SKILL.md) to provision instances, inspect billing, run tuning jobs, or download models | `npx skills add PAIR-Systems-Inc/goodmem-skills --skill goodmem-cloud` |

The default install applies to the current project. Add `-g` for an installation across projects. To select a specific release, append its Git tag to the repository name, for example `PAIR-Systems-Inc/goodmem-skills@v1.0.0`.

Skills provide instructions. To connect live tools, use the [built-in read-only Server MCP](https://docs.goodmem.ai/docs/reference/mcp/), the [Claude Code plugin](https://docs.goodmem.ai/docs/integrations/coding-agents/claude-code-plugin/), or the [Codex plugin](https://docs.goodmem.ai/docs/integrations/coding-agents/codex/). The instance skill also works with a configured core CLI or SDK. For Cloud management, install the GoodMem CLI and sign in with `goodmem cloud auth login`. [GoodMem Quick Start](https://goodmem.ai/quick-start)
