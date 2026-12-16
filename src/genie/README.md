# src/genie

- `benchmarks.py`: the 15 benchmark questions with their SQL (D-045). Used by `tools/genie_ground_truth.py` and `tools/genie_build_and_test.py`.
- `space.json`: the exported Genie space definition, written by `tools/genie_build_and_test.py build`. It holds the build workspace's space ID.
- `ground_truth.json`, `test_results.json`, `p3_check.json`: **working files from the build-time test, not the final-run evidence.** They were written before the clean-state reset, when 4 reviews were approved for Q12 and Q13, so some counts differ from the final state. The final-run Genie results, run against the live workspace after the last job run, are in [evidence/08_genie.md](../../evidence/08_genie.md).
