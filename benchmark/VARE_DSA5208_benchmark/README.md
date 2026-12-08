# VARE DSA5208 executable benchmark

12 isolated, deterministic Python tasks adapted from actual DSA5208 project semantics. Source files are referenced with archive and SHA256 in task.json. These are **small adapted exercises**, not full repository copies or claims of original defects.

Install: `pip install pytest`. Run `python validate.py` to confirm the initial repository fails and the reference solution passes both public and hidden tests.

For VARE: copy `tasks/` into `benchmark/tasks/`, merge `manifest.json` entries into the existing benchmark manifest, and preserve hidden tests and solution outside the agent workspace. VARE's existing task runner expects task IDs in the manifest.

Do not expose hidden_tests or solution to the tested agent. Do not mix results with original W2 without a new suite label.
