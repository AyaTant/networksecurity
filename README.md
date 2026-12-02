# Network Security: Phishing Website Detection (End-to-End ML Pipeline)

A production-style machine learning pipeline that classifies websites as phishing or legitimate from URL and page-level features. It covers data ingestion from MongoDB, validation with drift detection, preprocessing, model selection with hyperparameter search, experiment tracking, a FastAPI service for training and prediction, and an automated build and deployment workflow on AWS.

**Result:** the selected Random Forest scores **F1 0.972 (precision 0.971, recall 0.973)** on the held-out test set in the latest recorded run.

## Dataset

11,055 websites, 30 numeric features (for example `SSLfinal_State`, `URL_of_Anchor`, `having_IP_Address`, `Prefix_Suffix`, `web_traffic`) and a binary target `Result`. The data is in `Network_Data/phisingData.csv`.

## Pipeline

```
CSV  ->  MongoDB Atlas  ->  Ingestion  ->  Validation  ->  Transformation  ->  Model training  ->  FastAPI
                          (train/test)   (schema + drift)   (KNN imputer)     (5 models, grid search)   /train  /predict
```

| Stage | What it does | Code |
|---|---|---|
| Load | `push_data.py` loads the CSV into a MongoDB Atlas collection. | `push_data.py` |
| Ingestion | Reads the collection, writes a feature store and splits train and test sets. | `components/data_ingestion.py` |
| Validation | Checks the columns against `data_schema/schema.yaml` and runs a Kolmogorov-Smirnov test per feature (p-value threshold 0.05) to detect drift between train and test data. Writes a YAML drift report. | `components/data_validation.py` |
| Transformation | Imputes missing values with a `KNNImputer` inside a scikit-learn pipeline that is saved as a preprocessor. | `components/data_transformation.py` |
| Training | Tunes Random Forest, Decision Tree, Gradient Boosting, Logistic Regression and AdaBoost with `GridSearchCV` (3-fold), picks the best by test score and logs F1, precision and recall to MLflow on DagsHub. | `components/model_trainer.py` |
| Serving | FastAPI app with `/train` to run the full pipeline and `/predict` to score an uploaded CSV. | `app.py` |
| Cloud sync | Syncs artefacts and the final model to an S3 bucket. | `cloud/s3_syncer.py` |

The code follows a modular layout with typed config and artifact entities, custom exception handling and timestamped logging.

## Latest run

| Split | F1 | Precision | Recall |
|---|---|---|---|
| Train | 0.991 | 0.988 | 0.994 |
| Test | 0.972 | 0.971 | 0.973 |

The gap between train and test F1 is about 2 points, which suggests mild overfitting. The drift report for that run flags no feature as drifted (all KS p-values above 0.05).

## CI/CD

`.github/workflows/main.yaml` builds the Docker image, pushes it to Amazon ECR and deploys it on a self-hosted runner. Credentials are read from GitHub Actions secrets. The lint and unit-test steps are currently placeholders.

## Running it locally

```bash
git clone https://github.com/AyaTant/networksecurity.git
cd networksecurity
pip install -r requirements.txt
cp .env.example .env          # then add your MongoDB connection string
python push_data.py           # load the dataset into MongoDB
python main.py                # run the training pipeline
python app.py                 # start the API, then open http://localhost:8080/docs
```

Or with Docker:

```bash
docker build -t networksecurity .
docker run -p 8080:8080 --env-file .env networksecurity
```

## Next steps

- Replace the placeholder lint and test steps in CI with real ones (flake8 and pytest for each pipeline stage).
- Choose the model with F1 or recall instead of R², and compare with cross-validated scores.
- Add monitoring for prediction drift on live data.
- Keep generated artefacts, logs and credentials out of version control (the `.gitignore` now covers this).

## Tech stack

Python, scikit-learn, pandas, SciPy, MongoDB Atlas (PyMongo), MLflow, DagsHub, FastAPI, Uvicorn, Docker, GitHub Actions, Amazon ECR and S3.
