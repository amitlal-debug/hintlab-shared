# VPD9 source schema audit — 2026-12-05

Status: **blocked_scientific_gates**. This records actual local schemas, not the
fields desired by the protocol. No scientific reference rates were computed.

## Pinned primary sources

| Repository | Commit |
|---|---|
| [DAppSCAN](https://github.com/InPlusLab/DAppSCAN/tree/66a56619c44770e05c2db600fa6468115ff0dcd5) | `66a56619c44770e05c2db600fa6468115ff0dcd5` |
| [SmartBugs Wild](https://github.com/smartbugs/smartbugs-wild/tree/91ec17573d3e0f42cc7d4a6d2883b941901c26e5) | `91ec17573d3e0f42cc7d4a6d2883b941901c26e5` |
| [SmartBugs results](https://github.com/smartbugs/smartbugs-results/tree/f7b1728df62740f7e043f8f86645ad3a60465793) | `f7b1728df62740f7e043f8f86645ad3a60465793` |

The DAppSCAN and results recursive root Git trees are truncated. They are not
complete repository inventories. The separate DAppSCAN `SWCsource` tree is
complete (3,025 entries including directories; 948 blobs), as is its audit-report
tree (1,591 entries including directories). The Wild tree is complete.

## DAppSCAN

All 948 annotation JSON objects have exactly `filePath` and `SWCs`. All 1,646
annotation entries contain string `category`, `function`, and `lineNumber`.
`filePath` links each annotation file to a source file; all 948 linked source
files were downloaded as text at the pinned revision. 817 source blobs can also
be checked against the available root-tree blob IDs; 131 lie outside that
truncated inventory. All 948 annotation blobs were checked against the complete
SWC subtree. Local SHA256 hashes are recorded for every downloaded source.

The data has no explicit chain ID, address, source-to-deployment mapping, report
issue ID, or unambiguous report identity. The parent folder is retained as an
upstream project identity. It is **not** invented into an authoritative report
ID. `record_id` is a deterministic annotation position, **not** a unique issue.
`finding_id` and `report_identity` remain empty with explicit status columns.

Annotation category counts sum to 1,646 and match the nonzero counts in the
reviewed pilot CSV. That reconciles this snapshot's file annotations with the
pilot transcription. It does not reconcile unique audit issues or the paper's
1,618 weaknesses / 39,904 files with this repository snapshot. The unobserved
zero-count categories are not added as observed safe outcomes.

All 948 rows are excluded from strict inclusion because source-to-mainnet
deployment linkage is absent. A mainnet project name does not prove deployment
of every linked file. The audit-report and XLSX report/repository joins have not
been completed. No chain ID is inferred from Solidity text or a project name.

## SmartBugs Wild source and metadata

The pinned source tar contains 47,398 regular source files named
`contracts/<address>.sol`. Every source member's Git blob ID matches the complete
pinned Git tree. Archives are read by exact path as data; no archive code is
executed and no untrusted tar paths are extracted to the filesystem.

`contracts.csv.tar.gz` contains one `contracts.csv` (162,126,410 bytes), with
972,975 metadata rows. Columns: `address`, `nb_transaction`, `creation_date`,
`last_transaction_date`, `md5`, `compiler_version`, `name`, `balance`.
All 47,398 downloaded source addresses have metadata. The metadata count is not
the source-code cohort denominator. Compiler versions are upstream claims, not
fresh compilation results.

The pinned README documents an Ethereum BigQuery contract/transaction join and
Etherscan source retrieval. Address filenames provide upstream source-to-address
lineage. `chain_id=1` records that upstream mainnet collection claim, **not** an
independent RPC/bytecode verification. Project identities remain unknown. Strict
eligibility is false for every row pending the full project/family/split audit.

## SmartBugs results

`metadata/results_wild.json` is an object keyed by 47,451 addresses. Each value
contains a `tools` map plus summary fields. Each tool value contains raw
`vulnerabilities` and mapped `categories` counters. Expanding the maps produces
329,896 tool-export rows. It is not a complete nine-tools-by-address grid.

The address join yields 47,331 source/result matches, 120 result addresses
without a source, and 67 source addresses without an entry in the result export.
No inner join silently discards these unknowns. The source table and all result
rows preserve unmatched records and explicit `source_present`.

The export has no execution success, timeout, compile-failure, supported-category
coverage, or tool-version fields. Empty counters are **unknown**, not clean.
Every expanded `run_status` and `category_support` is explicitly unknown. Tool
version stays empty. Upstream mapped categories are retained verbatim; the
mapping identity is versioned by the results commit. No guessed DASP/SWC join is
introduced. The README identifies raw per-tool run directories; those full raw
logs have not been ingested. Therefore successful-analysis denominators cannot
yet be computed. This is a data-ingestion gap, not a claim that raw logs cannot
resolve it.

## Overlap and duplicates

The screen reads source text only from 500 Ben500 files (including Dev250) and
16,670 files in the historical `only contracts` directory. No evaluation label,
prediction, or category is used. 947 reference rows match raw bytes and 1,016
match token identity after removing comments/spacing while preserving strings
and token boundaries. These counts overlap and must not be summed. Twelve
reference files could not be lexically normalized and remain unknown.

| Source | Raw unique / extra duplicates | Token unique / extra duplicates |
|---|---:|---:|
| DAppSCAN | 936 / 12 | 918 / 30 |
| Wild | 47,398 / 0 | 46,973 / 413 |

The existing conservative AST normalizer was inspected and is unchanged. Its
alpha-renaming, import/inheritance/assembly fallbacks and ambiguous-scope limits
remain relevant. A complete reference-corpus AST family pass, whole-project
closure and new holdout reservation were **not completed**. Exact matches are
not a substitute. All rows remain quarantined from rate computation, including
rows without an observed exact match. Unknown provenance is not independence.

## Licensing and integrity

Wild/results repository metadata declares Apache-2.0. Wild README explicitly
excludes contract source files from that blanket license; original licenses are
retained. DAppSCAN root metadata supplies no repository license in this audit.
Raw contracts and reports remain in ignored local research storage. No raw
corpus was redistributed, committed, pushed or deployed.

`source_files_manifest.json` records each local upstream path, bytes and SHA256.
`source_manifest.json` records pins, archive hashes, schemas, artifact hashes,
counts, gates and blockers. A local digest proves byte identity; it does not
prove correct labels, representative sampling or scientifically valid splits.
