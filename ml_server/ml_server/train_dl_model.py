"""
Deep Learning Model Training for PhishGuard
Implements Keras Sequential Neural Network for phishing detection
"""

import os
import sys
import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import warnings

warnings.filterwarnings('ignore')

# CONFIG
DATASET_PATH = "phishing_data.csv"
MODEL_FILE = "phishing_dl_model.h5"
SCALER_FILE = "feature_scaler.pkl"

def create_neural_network(input_dim=14):
    """
    Create Keras Sequential Neural Network
    
    Architecture:
    Input(14) → Dense(64,relu) → Dropout(0.3) → BatchNorm
               → Dense(32,relu) → Dropout(0.2) → BatchNorm
               → Dense(16,relu) → Dropout(0.1)
               → Dense(1,sigmoid) → Output
    """
    model = keras.Sequential([
        layers.Dense(64, activation='relu', input_dim=input_dim, name='input_layer'),
        layers.BatchNormalization(),
        layers.Dropout(0.3),
        
        layers.Dense(32, activation='relu', name='hidden_layer_1'),
        layers.BatchNormalization(),
        layers.Dropout(0.2),
        
        layers.Dense(16, activation='relu', name='hidden_layer_2'),
        layers.Dropout(0.1),
        
        layers.Dense(1, activation='sigmoid', name='output_layer')
    ])
    
    # Compile with Adam optimizer and binary crossentropy loss
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=0.001),
        loss='binary_crossentropy',
        metrics=[
            keras.metrics.BinaryAccuracy(name='binary_accuracy'),
            keras.metrics.Precision(name='precision'),
            keras.metrics.Recall(name='recall'),
            keras.metrics.AUC(name='auc')
        ]
    )
    
    return model

def load_and_prepare_data(dataset_path):
    """Load and prepare training data"""
    
    # Check if dataset exists
    if not os.path.exists(dataset_path):
        print(f"❌ Error: '{dataset_path}' not found!")
        print("Creating synthetic training data instead...")
        return create_synthetic_data()
    
    print(f"Loading dataset from {dataset_path}...")
    try:
        df = pd.read_csv(dataset_path)
        print(f"✅ Loaded {len(df)} samples")
        print(f"Columns: {list(df.columns)}")
        
        # Clean column names
        df.columns = [c.strip() for c in df.columns]
        
        # Find label column
        label_col = None
        possible_label_names = ['label', 'status', 'phishing', 'class', 'type', 'result']
        
        for col in df.columns:
            if col.lower() in possible_label_names:
                label_col = col
                break
        
        if not label_col:
            label_col = df.columns[-1]
        
        print(f"✅ Using '{label_col}' as label column")
        df.rename(columns={label_col: 'label'}, inplace=True)
        
        # Normalize labels
        df['label'] = df['label'].astype(str).str.lower()
        label_map = {
            '0': 0, 'good': 0, 'safe': 0, 'benign': 0,
            '1': 1, 'bad': 1, 'phishing': 1, 'malicious': 1
        }
        df['target'] = df['label'].map(label_map)
        df.dropna(subset=['target'], inplace=True)
        
        print(f"✅ Using {len(df)} valid samples for training")
        
        # Extract features and target
        X = df.drop(columns=['label', 'target'])
        y = df['target'].astype(int).values
        
        return X, y, list(X.columns)
        
    except Exception as e:
        print(f"❌ Error loading dataset: {e}")
        print("Creating synthetic training data instead...")
        return create_synthetic_data()

def create_synthetic_data(n_samples=1000):
    """Create synthetic training data for demonstration"""
    print(f"Generating {n_samples} synthetic training samples...")
    
    # Feature names matching the 14-feature specification
    feature_names = [
        'qty_dot_url', 'qty_hyphen_url', 'qty_underline_url', 'qty_slash_url',
        'qty_questionmark_url', 'qty_equal_url', 'qty_at_url', 'qty_and_url',
        'qty_exclamation_url', 'qty_space_url', 'qty_tilde_url', 'qty_comma_url',
        'qty_plus_url', 'qty_asterisk_url'
    ]
    
    # Generate random features
    X = np.random.randint(0, 15, size=(n_samples, 14))
    
    # Create labels based on heuristic rules
    # Higher count of special characters = more likely phishing
    special_char_count = np.sum(X[:, [1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]], axis=1)
    y = (special_char_count > np.median(special_char_count)).astype(int)
    
    # Balance classes
    phishing_count = np.sum(y)
    safe_count = len(y) - phishing_count
    print(f"✅ Generated samples: Safe: {safe_count}, Phishing: {phishing_count}")
    
    df = pd.DataFrame(X, columns=feature_names)
    return df, y, feature_names

def train_deep_learning_model():
    """Main training function"""
    print("\n" + "="*60)
    print("🔷 DEEP LEARNING MODEL TRAINING")
    print("="*60)
    
    # Step 1: Load and prepare data
    print("\n[STEP 1] Loading and preparing data...")
    data = load_and_prepare_data(DATASET_PATH)
    
    if len(data) == 3:  # Synthetic data case
        X, y, feature_names = data
    else:  # CSV data case
        X, y, feature_names = data
    
    print(f"Feature count: {len(feature_names)}")
    print(f"Features: {feature_names}")
    
    # Step 2: Normalize features
    print("\n[STEP 2] Normalizing features...")
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Save scaler
    joblib.dump(scaler, SCALER_FILE)
    print(f"✅ Scaler saved to {SCALER_FILE}")
    
    # Step 3: Split data
    print("\n[STEP 3] Splitting data (60% train, 20% val, 20% test)...")
    X_train, X_temp, y_train, y_temp = train_test_split(
        X_scaled, y, test_size=0.4, random_state=42, stratify=y
    )
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.5, random_state=42, stratify=y_temp
    )
    
    print(f"✅ Training: {len(X_train)} samples")
    print(f"✅ Validation: {len(X_val)} samples")
    print(f"✅ Testing: {len(X_test)} samples")
    
    # Step 4: Create and train model
    print("\n[STEP 4] Creating neural network...")
    model = create_neural_network(input_dim=X_train.shape[1])
    
    print("\nModel Architecture:")
    model.summary()
    
    print("\n[STEP 5] Training the model...")
    print("(This will take about 30-60 seconds)\n")
    
    history = model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=50,
        batch_size=32,
        verbose=1,
        callbacks=[
            keras.callbacks.EarlyStopping(
                monitor='val_loss',
                patience=5,
                restore_best_weights=True
            )
        ]
    )
    
    # Step 6: Evaluate on test set
    print("\n[STEP 6] Evaluating on test set...")
    y_pred_proba = model.predict(X_test, verbose=0)
    y_pred = (y_pred_proba > 0.5).astype(int).flatten()
    
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, zero_division=0)
    recall = recall_score(y_test, y_pred, zero_division=0)
    auc = roc_auc_score(y_test, y_pred_proba)
    
    print(f"✅ Test Accuracy: {accuracy*100:.2f}%")
    print(f"✅ Test Precision: {precision*100:.2f}%")
    print(f"✅ Test Recall: {recall*100:.2f}%")
    print(f"✅ Test AUC: {auc:.4f}")
    
    # Step 7: Save model
    print(f"\n[STEP 7] Saving model...")
    model.save(MODEL_FILE)
    print(f"✅ Model saved to {MODEL_FILE}")
    
    # Save metadata
    metadata = {
        'feature_names': feature_names,
        'input_dim': X_train.shape[1],
        'accuracy': float(accuracy),
        'precision': float(precision),
        'recall': float(recall),
        'auc': float(auc)
    }
    joblib.dump(metadata, 'model_metadata.pkl')
    print(f"✅ Metadata saved to model_metadata.pkl")
    
    print("\n" + "="*60)
    print("✨ TRAINING COMPLETE!")
    print("="*60)
    print(f"\nFiles created:")
    print(f"  1. {MODEL_FILE} - Trained neural network")
    print(f"  2. {SCALER_FILE} - Feature scaler")
    print(f"  3. model_metadata.pkl - Training metadata")
    print("\nYou can now use app.py to make predictions!")
    print("="*60 + "\n")

if __name__ == "__main__":
    train_deep_learning_model()
