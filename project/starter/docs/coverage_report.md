# Test Coverage Report

**Verification date:** 2026-12-26

**Test result:** 101 passed

**Application-module coverage:** 98%

**Overall coverage with `--cov=.`:** 99%

## Command

```bash
python -m pytest tests/ --cov=. --cov-report=html --cov-report=term
```

The command writes the detailed HTML report to `htmlcov/`. The project ignores
that generated directory, so this Markdown file records the summary in the
repository.

## Application module summary

| Module | Statements | Missed | Coverage |
| --- | ---: | ---: | ---: |
| `main.py` | 50 | 1 | 98% |
| `utils/answer_checker.py` | 4 | 0 | 100% |
| `utils/data_loader.py` | 84 | 1 | 99% |
| `utils/errors.py` | 7 | 0 | 100% |
| `utils/history_store.py` | 52 | 2 | 96% |
| `utils/models.py` | 34 | 0 | 100% |
| `utils/quiz_engine.py` | 55 | 1 | 98% |
| `utils/selection_strategy.py` | 14 | 1 | 93% |
| `utils/stats.py` | 4 | 0 | 100% |
| `utils/strategies/adaptive.py` | 16 | 0 | 100% |
| `utils/strategies/random_order.py` | 12 | 0 | 100% |
| `utils/strategies/sequential.py` | 6 | 0 | 100% |
| `utils/strategy_factory.py` | 17 | 0 | 100% |
| `utils/ui.py` | 46 | 2 | 96% |
| **Application total** | **401** | **8** | **98%** |

The 99% project-wide result includes the test modules in the measured source
set. The application-only command keeps the production-code coverage figure
separate from test-code coverage.
