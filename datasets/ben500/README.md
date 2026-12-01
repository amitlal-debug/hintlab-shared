# Ben 500 — frozen development sample

500 records: 250 labelled vulnerable and 250 labelled clean, exported from
`smart_llama_dpo_500_balanced_le512.csv`. Comments were removed; source labels
were retained without independent verification. This is the same prepared
sample used in the initial knowledge-card experiments, not the later 250 subset.

`preparation.json` records original/prepared checksums and known limitations.
The sample has 496 unique prepared sources (four exact duplicate pairs).
It has already been used for development; it is not an unseen test set.
Its relationship/overlap with the large DAppSCAN/FORGE corpus is unverified.

Use the portal's dataset selector or supply both runner options:
`--csv datasets/ben500/dataset.csv --contracts-dir datasets/ben500/contracts`.
Choosing fewer than 500 uses the existing seeded sampler; it does not guarantee
an exactly balanced smaller subset. Choosing 500 uses all rows (250/250).
