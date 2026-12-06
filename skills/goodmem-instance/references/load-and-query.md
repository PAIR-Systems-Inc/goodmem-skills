# Load a corpus and verify retrieval

Use this pattern when the user brings files, structured records, or both. The worked example uses two editions of a product manual and a support export. Substitute the user's sources, identifiers, metadata and questions.

## Select the destination

Use the instance profile selected for the task throughout the import. Export `GOODMEM_PROFILE` in the working shell. The examples use the core CLI, Bash and jq; the optional CSV helper uses Python 3. On a hosted instance, `goodmem cloud instance connect` can create that profile. List spaces with `goodmem space list`. For a new space, use an embedder registered on this instance:

```sh
goodmem embedder list --format json
goodmem space create --name "Product support" --embedder-id "$EMBEDDER_ID"
```

Use the returned space UUID as `SPACE_ID`. If no embedder is available, follow [endpoint registration](https://docs.goodmem.ai/docs/how-to/endpoint-registration/) for the selected provider. For an existing space, confirm its identity and access scope. The instance and its configured embedding provider process the selected content.

## Ingest files

Upload original documents directly when GoodMem supports their format. For a new corpus, pilot a representative file first. Wait for it to finish and inspect a retrieved passage before importing the rest, especially when a scan may require OCR. Keep the pilot's ID and exclude it from the remaining input. Use one of these paths for each file:

- **Folder with common settings.** Point `MANUAL_DIR` at a staging folder containing only files that need the same settings. Keep files that require individual version tags outside that folder. Preview with `goodmem memory create-batch --space-id "$SPACE_ID" --dir "$MANUAL_DIR" --dry-run`. Then run the same command without `--dry-run` for an authorized import. Batch imports store the relative path under `filename`. Some CLI versions print an upload count during preview. Only the actual import produces memories.
- **Files requiring metadata filters.** Use individual uploads with explicit metadata. For example, issue the following for edition 2.0 and use its own file and version for edition 1.0. Use the same relative source-path convention for all filename values. A version filter excludes files whose metadata has no version field.

```sh
goodmem memory create --space-id "$SPACE_ID" --file "$MANUAL_V2" \
  --metadata '{"source":"product-manual","version":"2.0","filename":"manual-2.0.pdf"}'
```

Check `goodmem memory create --help` or `create-batch --help` for chunking defaults. On v1.0.345 both commands default to recursive chunking. If your pilot uses a different strategy, pass it explicitly on each upload, for example `--chunking sentence` plus the chosen bounds. Newer versions can inherit the space default.

Keep each source path and returned memory ID. For a large folder, retain the actual batch's counts and reconcile the `filename` metadata from the paginated memory list with the intended files. On partial success, retry only verified missing files. Investigate failed memories using their processing history. Blindly replaying the batch can duplicate successful uploads.

## Transform structured records

Choose a record boundary that yields an independently useful passage. Keep the source identifier and fields you intend to filter on as metadata. For the ticket example, one resolved ticket becomes one problem-and-resolution memory. The optional [Python helper](../scripts/prepare_tickets.py) reads UTF-8 CSV with these columns:

```csv
ticket_id,status,version,problem,resolution
T-104,resolved,2.0,How do I export a report?,Open Reports and select Download.
T-055,resolved,1.0,How do I export a report?,Open File and select Export.
```

The example expects those exact header names. Map other schemas and status values before running it. The helper selects rows marked `resolved`, omits unselected columns, preserves quoted or multiline CSV values, and derives a repeatable memory ID from the destination space, source system and ticket ID. Review the selected free text for sensitive content. Omitting an email column cannot remove an address pasted into a resolution.

Use a new private working directory outside the source folder. Set `INSTANCE_SKILL_DIR` to the installed `goodmem-instance` directory and `TICKETS_CSV` to the input's absolute path. Prepare and inspect the JSON Lines file locally before uploading. Only proceed after preparation exits successfully. On a validation error no rows are emitted; retry with a new output path if the failed attempt left an empty file.

```sh
(
  umask 077
  set -C
  python3 "$INSTANCE_SKILL_DIR/scripts/prepare_tickets.py" "$TICKETS_CSV" \
    --space-id "$SPACE_ID" --source support > tickets.jsonl
)
```

For a reviewed file, the following Bash block uploads one memory per row. Use a fresh working directory for the initial import. The loop records a receipt per accepted ID. Keep the reviewed input and receipts together. If these records need the space's custom chunking on v1.0.345, pass the strategy and bounds to the loop's create command as well.

```bash
(
  set -euo pipefail
  umask 077
  mkdir -p receipts
  while IFS= read -r record; do
    id=$(jq -er '.id' <<< "$record")
    if [[ -f "receipts/$id.ok" ]]; then continue; fi
    metadata=$(jq -ce '.metadata' <<< "$record")
    jq -erj '.content' <<< "$record" |
      goodmem memory create --space-id "$SPACE_ID" --id "$id" \
        --content-type text/plain --metadata "$metadata" > "receipts/$id.pending"
    mv "receipts/$id.pending" "receipts/$id.ok"
  done < tickets.jsonl
)
```

**Interrupted import.** If an ID has a pending receipt or returns an existing-ID conflict, locate it in the target space's paginated memory list. Compare its metadata and original content (`goodmem memory get "$id"`) with the prepared row. For a match, mark the receipt `.ok`. Retry verified missing IDs, then run the loop again with the same input. A conflicting record needs reconciliation before it can count as accepted.

**Revised export.** Compare the new prepared file with the previous verified input by ID. An append-only update can import the added records alone. For example, in a fresh directory start from two reviewed JSON Lines files for the same source and space:

```sh
jq -nc --slurpfile old previous.jsonl --slurpfile new revised.jsonl '
  ($old | INDEX(.id)) as $before | $new[] |
  select($before[.id] == null)' > tickets.jsonl
jq -nc --slurpfile old previous.jsonl --slurpfile new revised.jsonl '
  ($old | INDEX(.id)) as $before | $new[] |
  select($before[.id] != null and $before[.id] != .) | .id'
```

The second command identifies changed records. If the goal is to replace the searchable snapshot, build the revised corpus in a new space, regenerate IDs using that space, verify it and then switch the application's space when authorized. Retain the previous space until its disposition is decided. An ID missing from a later export is insufficient reason to delete a memory.

## Verify the result

1. Run `goodmem memory list --space-id "$SPACE_ID" --format json`. Follow pagination. Reconcile the intended IDs or filenames, count completed and failed items, and poll pending items with a delay. Use `--include-history` for failures. Search for a distinctive phrase and inspect the chunk to catch extraction problems, such as a PDF with no readable text. Adjust extraction or chunking based on a small sample.
2. Ask a version-specific question. In the sample above, version 2.0 should return **Reports → Download** and cite T-104 or the matching manual passage. Version 1.0 should return **File → Export**. Check the returned memory against its source metadata; include a page if available.

```sh
goodmem memory retrieve --space-id "$SPACE_ID" \
  --filter "CAST(val('$.version') AS TEXT) = '2.0'" \
  --no-abstract --format json "How do I export a report?"
```

3. Ask a question the reviewed corpus does not answer, such as which subscription tiers include export in the two-row fixture. A similar passage can still score highly. If it does not support the answer, report that the requested fact was not found.
4. If tuning is next, report the hosted instance ID, space UUID, source and processing counts, and one verified retrieval. The Cloud plan counts eligible passages and estimates how many test queries the corpus can support.

[Ingestion and chunking](https://docs.goodmem.ai/docs/how-to/optimize-document-ingestion/) · [Metadata filters](https://docs.goodmem.ai/docs/how-to/metadata-filters/)
