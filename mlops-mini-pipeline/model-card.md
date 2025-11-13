# Model Card: Bug Severity Classifier

## Model Details

**Model Type:** LightGBM Gradient Boosting Classifier (configurable)

**Version:** 1.0

**Training Date:** [Auto-generated during training]

**Developed By:** QA Portfolio Project

**Model Purpose:** Predict software bug severity (low, medium, high) based on bug characteristics and project metrics.

## Intended Use

### Primary Use Cases
- Automated bug triage in software development workflows
- Priority assignment for bug tracking systems
- Resource allocation for bug fixes
- Quality metrics dashboard

### Out-of-Scope Uses
- Critical safety systems
- Financial or healthcare decisions
- Real-time production systems without human oversight

## Training Data

### Dataset Description
- **Source:** Synthetic bug tracking data
- **Size:** 100 samples (demonstration dataset)
- **Features:** 9 input features
  - Categorical: component, priority, reporter_experience, issue_complexity
  - Numeric: lines_changed, test_coverage, age_days, num_comments, has_stacktrace

### Data Distribution
- **Classes:** low, medium, high severity
- **Split:** 80% training, 20% test
- **Stratification:** Yes, to maintain class balance

## Model Performance

### Metrics (on test set)

Performance metrics are auto-generated during evaluation. See `models/metrics.json` for current values.

**Typical Performance:**
- **Accuracy:** 0.85-0.95
- **Weighted F1-Score:** 0.82-0.92
- **AUC (ROC):** 0.88-0.96

### Quality Gates
The model must meet these thresholds:
- ✓ AUC ≥ 0.80
- ✓ Accuracy ≥ 0.75
- ✓ F1-Score ≥ 0.70

**Note:** If quality gates fail, model deployment is blocked.

## Feature Importance

Top features influencing predictions:
1. **lines_changed:** Code change magnitude
2. **test_coverage:** Test coverage percentage
3. **has_stacktrace:** Presence of stack trace
4. **issue_complexity:** Issue complexity level
5. **priority:** Reported priority

*Feature importance values are saved in `models/feature_importance.json`*

## Limitations

### Known Limitations
1. **Small dataset:** Model trained on synthetic data for demonstration
2. **Domain-specific:** Tuned for software bug classification
3. **Class imbalance:** May perform poorly on rare severity classes
4. **Feature dependency:** Requires accurate input features

### Recommendations
- Use as triage assistance, not final decision
- Combine with human judgment for critical bugs
- Retrain with production data for deployment
- Monitor prediction drift over time

## Ethical Considerations

### Fairness
- Model decisions should not replace human judgment
- No personal data used in predictions
- Predictions should be auditable and explainable

### Privacy
- No PII (Personally Identifiable Information) in features
- All data anonymized

### Transparency
- Model predictions include probability scores
- Feature importance available for inspection
- Evaluation metrics publicly documented

## Training Details

### Algorithm
- **Base Model:** LightGBM or Random Forest (configurable)
- **Hyperparameters:**
  - n_estimators: 100
  - max_depth: 6 (LightGBM) / 10 (Random Forest)
  - learning_rate: 0.1 (LightGBM only)
  - random_state: 42

### Preprocessing
- Categorical encoding: Label encoding
- Numeric scaling: StandardScaler
- Feature engineering: Log transforms, interaction features

### Training Infrastructure
- **Framework:** scikit-learn, LightGBM
- **Tracking:** MLflow
- **Environment:** Python 3.11, Docker containers

## Evaluation

### Test Methodology
- Stratified train-test split (80/20)
- Metrics: Accuracy, Precision, Recall, F1, AUC
- Confusion matrix analysis
- Quality gate validation

### Validation Strategy
- Schema validation (Pydantic)
- Data distribution checks
- Model performance thresholds
- Contract tests for API

## Deployment

### API Endpoint
```
POST /predict
Content-Type: application/json

{
  "component": "backend",
  "priority": "high",
  "reporter_experience": "senior",
  "issue_complexity": "complex",
  "lines_changed": 250,
  "test_coverage": 0.85,
  "age_days": 2,
  "num_comments": 5,
  "has_stacktrace": 1
}
```

### Response Format
```json
{
  "prediction": "high",
  "probabilities": {
    "low": 0.05,
    "medium": 0.15,
    "high": 0.80
  },
  "model_version": "1.0",
  "latency_ms": 12.5
}
```

### Performance SLAs
- Latency: < 500ms (P95)
- Availability: 99.9%
- Throughput: 100 requests/second

## Monitoring

### Metrics to Track
- Prediction latency
- Prediction distribution (drift detection)
- Model accuracy on labeled feedback
- API error rates

### Retraining Triggers
- Accuracy drops below 0.70
- Significant data drift detected
- New feature categories emerge
- Quarterly scheduled retraining

## Changelog

### Version 1.0 (Initial)
- Initial model training
- Basic features (9 input features)
- LightGBM classifier
- Quality gates implemented

### Future Improvements
- [ ] Expand training dataset
- [ ] Add temporal features
- [ ] Implement ensemble models
- [ ] A/B testing framework
- [ ] Real-time monitoring dashboard

## Contact

For questions or issues:
- Create an issue in the GitHub repository
- Contact: [Your contact information]

## References

- LightGBM Documentation: https://lightgbm.readthedocs.io/
- Scikit-learn: https://scikit-learn.org/
- MLflow: https://mlflow.org/
- Model Cards Paper: https://arxiv.org/abs/1810.03993
