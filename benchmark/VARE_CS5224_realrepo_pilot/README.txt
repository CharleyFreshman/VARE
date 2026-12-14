VARE CS5224 Real-Repository Benchmark — Pilot v2

Frozen upstream:
sctham26/CS5224-Project, branch integration
commit 219273c2af35fba18c6d121e07f2a2eb0bbb9bfb

10 tasks:
01 entity/discovery-analysis consistency
02 insufficient peer semantics
03 tenant data isolation
04 job idempotency and dispatch retry
05 worker lease expiry recovery
06 upload retry state
07 authentication error contract
08 datasource cache invalidation
09 peer fallback minimum size
10 tenant S3 IAM prefix policy

Layout:
tasks/<id>/repo/        Agent-visible code and public tests
tasks/<id>/hidden_tests/ evaluator-only tests
tasks/<id>/solution/    gold implementation
tasks/<id>/gold.patch   minimal expected patch
tasks/<id>/task.json    prompt, difficulty, provenance, visibility
tasks/<id>/validate.py  initial-fails / gold-passes validation

Run:
python tasks/<id>/validate.py
python validate_all.py

Important fidelity note:
Each task is a curated, offline-testable repository slice mapped to real upstream modules/contracts. It does not contain the entire 4.5 MB AWS deployment or credentials. Some tasks use minimal executable adapters for cloud/frontend contracts so the evaluator can run without AWS, Cognito, RDS, S3 or SQS. `task.json` preserves the exact upstream provenance and affected module mapping. For final research claims, keep this suite labelled as a curated repository-derived benchmark, not an unmodified full-repository benchmark.
