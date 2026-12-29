## How to Train and Use the Deep Learning Neural Network

### Quick Start

#### Step 1: Install Dependencies
```bash
cd ml_server/ml_server
pip install -r requirements.txt
```

#### Step 2: Train the Neural Network
```bash
python train_dl_model.py
```

This will:
- Load training data from `phishing_data.csv` (or generate synthetic data)
- Create a Keras Sequential Neural Network with 14 input features
- Train for 50 epochs with early stopping
- Save:
  - `phishing_dl_model.h5` - The trained neural network model
  - `feature_scaler.pkl` - Feature normalization scaler
  - `model_metadata.pkl` - Training metrics and metadata

#### Step 3: Start the ML Server
```bash
python app.py
```

The server will automatically:
1. Try to load the Deep Learning model first
2. Fall back to Random Forest if DL model not available
3. Start FastAPI server on http://localhost:8000

### Neural Network Architecture

```
Input Layer (14 features)
    ↓
Dense(64, relu) + BatchNormalization + Dropout(0.3)
    ↓
Dense(32, relu) + BatchNormalization + Dropout(0.2)
    ↓
Dense(16, relu) + Dropout(0.1)
    ↓
Dense(1, sigmoid) → Output: Phishing Probability (0-1)
```

### 14 Input Features Analyzed

1. **qty_dot_url** - Number of dots in URL
2. **qty_hyphen_url** - Number of hyphens
3. **qty_underline_url** - Number of underscores
4. **qty_slash_url** - Number of slashes
5. **qty_questionmark_url** - Number of question marks (query params)
6. **qty_equal_url** - Number of equal signs (parameter assignments)
7. **qty_at_url** - Number of @ symbols
8. **qty_and_url** - Number of & symbols
9. **qty_exclamation_url** - Number of exclamation marks
10. **qty_space_url** - Number of spaces
11. **qty_tilde_url** - Number of tildes
12. **qty_comma_url** - Number of commas
13. **qty_plus_url** - Number of plus signs
14. **qty_asterisk_url** - Number of asterisks

### Training on Your Own Dataset

Replace `phishing_data.csv` with your dataset. The script expects:
- A CSV file with URL features as columns
- A label column (named 'label', 'status', 'phishing', or 'class')
- Labels should be: 0/good/safe/benign for legitimate URLs, 1/bad/phishing/malicious for phishing

Example format:
```
qty_dot_url,qty_hyphen_url,...,label
5,2,0,3,1,0,0,1,0,0,0,0,0,0,0
3,1,0,2,0,0,1,0,0,0,0,0,0,0,1
...
```

### Testing the Model

After training, test predictions via API:

```bash
curl -X POST http://localhost:8000/api/v1/scan \
  -H "Content-Type: application/json" \
  -d '{"url": "https://suspicious-login-verify.tk"}'
```

Response will show model prediction with risk score.

### Performance Metrics

The training script displays:
- **Accuracy** - Overall correctness
- **Precision** - True positive rate for phishing detection
- **Recall** - Percentage of phishing URLs caught
- **AUC** - Area under ROC curve (model discrimination ability)

### Troubleshooting

**"TensorFlow not installed"**
```bash
pip install tensorflow keras
```

**"phishing_data.csv not found"**
The script will generate synthetic data automatically for demonstration.

**"Model not loading"**
Check that all three files exist:
- `phishing_dl_model.h5`
- `feature_scaler.pkl`
- `model_metadata.pkl`

### Model Comparison

| Aspect | Deep Learning | Random Forest |
|--------|---|---|
| Training Time | ~1-2 minutes | ~10-30 seconds |
| Inference Speed | ~10-20ms | ~5-10ms |
| Accuracy | 85-95% (typically higher) | 75-85% |
| Overfitting Risk | Medium (with dropout) | Low |
| Interpretability | Low | High |

The system uses **Deep Learning first** (preferred) and falls back to Random Forest if not available.
