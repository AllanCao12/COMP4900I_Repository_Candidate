# Original mixed-training actor-eligible counts

These ten batch-level rollout logs come from the original B/D policy fits. Each log was imported from the run whose final checkpoint and configuration matched both hashes in the report's unified model index. The provenance file records the source-run name and checksums.

Each rollout collects 4,096 environment frames. A frame has three agent-step terms and can exclude at most one actor term. The training logs give the fraction of each batch's environment frames with an executed freeze. Multiplying by 4,096 gives the exact number of excluded actor terms in that batch. The same frames remain in the value-estimation and critic data. A and C have no scheduled freezes.

Run `python -B evidence/mixed_training_counts/audit_counts.py` from the archive root to regenerate the count table.
