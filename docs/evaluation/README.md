# AI Evaluation

Run the deterministic mock classifier against the synthetic dataset:

```bash
python scripts/evaluate_mock_classifier.py
```

The script writes:

```text
docs/evaluation/mock-evaluation.json
```

Metrics include category accuracy, priority accuracy, confusion matrices, and average confidence by predicted category.
