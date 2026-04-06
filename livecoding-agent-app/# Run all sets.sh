# Run all sets
uv run python tests/run_evaluation_tests.py run --all

# Run specific sets
uv run python tests/run_evaluation_tests.py run --sets 1 3

# Run multiple iterations for statistical analysis
uv run python tests/run_evaluation_tests.py run --all --iterations 3

# Regenerate report from existing results
uv run python tests/run_evaluation_tests.py report


# Re-run everything (generates both .md and .html)
uv run python tests/run_evaluation_tests.py run --all

# Regenerate reports from existing results
uv run python tests/run_evaluation_tests.py report

# Reports are at:
# eval_results/run_*/EVALUATION_REPORT.md
# eval_results/run_*/EVALUATION_REPORT.html