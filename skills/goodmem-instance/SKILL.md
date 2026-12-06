---
name: goodmem-instance
description: Search and cite memories, ingest documents into a memory space, or integrate a GoodMem instance with an SDK. Use for both self-hosted and Cloud-hosted instances.
---

# Use a GoodMem instance

Work on the instance and memory space the user selected. A managed instance exposes the same memory API as a self-hosted one. Searching, saving, and writing application code are instance tasks. Workspace billing, provisioning, and model tuning belong to GoodMem Cloud.

## Pick the connection

- **Built-in Server MCP** at the instance's REST origin plus `/mcp` is read-only by design. Discover its tools, list visible spaces with `goodmem_list_spaces`, and search with `goodmem_retrieve`. It is a complete connection for answering questions about existing documents. [Server MCP and authentication](https://docs.goodmem.ai/docs/reference/mcp/)
- **Hosted gateway** uses browser sign-in and operates on the managed instance selected there. **Direct stdio MCP** uses the instance REST URL and an instance API key. Both expose `goodmem_memories_retrieve`. Inspect the connected server's tools and schemas for supported writes. If multiple connections could match, resolve the target before reading or writing. Keep a read-only connection read-only unless the user wants to set up write access.
- **Core CLI** uses a gRPC endpoint and an instance API key or a saved profile. Select a profile for the command with `GOODMEM_PROFILE`. SDKs use the instance REST base URL. Keep credentials in the user's configured client or environment. A self-hosted instance works independently of a Cloud account. [CLI profiles](https://docs.goodmem.ai/docs/reference/cli/profile/goodmem_profile/) · [Language SDK references](https://docs.goodmem.ai/docs/reference/sdk/)

## Load a corpus

For a folder, structured export, empty space, or version-sensitive search, follow [From manuals and tickets to a cited answer](references/load-and-query.md). It covers choosing an embedder, preparing a space, preserving source IDs and versions, checking processing failures, and testing retrieval. If the goal includes Cloud tuning, hand off the hosted instance ID, space UUID, processing counts and a verified retrieval to the Cloud workflow. The fine-tune planner measures passages separately.

## Answer a question from memory

1. Resolve the requested space by name or ID. With the CLI, use `goodmem space list`.
2. Search for the user's question. For example, with the space UUID in `SPACE_ID`:

   ```sh
   goodmem memory retrieve --space-id "$SPACE_ID" "What does the guide say about backups?"
   ```

3. Ground the answer in the returned passage. Include the source document or memory ID and page when available. If retrieval is empty or partial, say what the search returned.

## Save and verify a document

Use a write-capable connection to the chosen instance. With a configured CLI profile, ingest the requested file into the chosen space:

```sh
goodmem memory create --space-id "$SPACE_ID" --file "$DOCUMENT"
goodmem memory list --space-id "$SPACE_ID" --format json
```

Keep the returned memory ID. Check that specific memory's processing status using the connected tool or the paginated list. For a read-after-write request, poll with a short delay until `COMPLETED`, or report the last observed state if processing is still underway. On `FAILED`, report the failure details. Once complete, search for a distinctive passage and verify that the hit belongs to the new memory. An accepted upload alone does not establish that the document is searchable.

For integration code, use the [maintained reference for the project's language](https://docs.goodmem.ai/docs/reference/sdk/) and match the installed SDK version. Preserve the instance URL, space selection, and asynchronous processing steps in the application's workflow.
