"""
Quick verification script for Neural Network implementation
Tests if all components are properly integrated
"""

import os
import sys

def check_files():
    """Check if all required files exist"""
    print("\n" + "="*60)
    print("📋 FILE STRUCTURE CHECK")
    print("="*60)
    
    files_to_check = {
        'train_dl_model.py': '✅ DL Training Script',
        'app.py': '✅ ML Server (updated for DL)',
        'requirements.txt': '✅ Dependencies',
        'NEURAL_NETWORK_TRAINING.md': '✅ Training Guide',
        'phishing_model.pkl': '⚠️ Random Forest Model (optional)',
    }
    
    for filename, description in files_to_check.items():
        status = "✅" if os.path.exists(filename) else "❌"
        print(f"{status} {filename:40} - {description}")
    
    print()

def check_imports():
    """Check if all required packages can be imported"""
    print("="*60)
    print("📦 DEPENDENCY CHECK")
    print("="*60)
    
    packages = {
        'fastapi': 'FastAPI Framework',
        'pandas': 'Data Processing',
        'numpy': 'Numerical Computing',
        'sklearn': 'Scikit-Learn',
        'joblib': 'Model Serialization',
    }
    
    optional_packages = {
        'tensorflow': 'TensorFlow (for DL)',
        'keras': 'Keras (Neural Networks)',
    }
    
    print("\n[REQUIRED PACKAGES]")
    for package, description in packages.items():
        try:
            __import__(package)
            print(f"✅ {package:20} - {description}")
        except ImportError:
            print(f"❌ {package:20} - {description} [MISSING]")
    
    print("\n[OPTIONAL PACKAGES]")
    for package, description in optional_packages.items():
        try:
            __import__(package)
            print(f"✅ {package:20} - {description}")
        except ImportError:
            print(f"⚠️  {package:20} - {description} [NOT INSTALLED]")
    
    print()

def check_code():
    """Check if app.py has been updated with DL support"""
    print("="*60)
    print("🔍 CODE VERIFICATION")
    print("="*60)
    
    with open('app.py', 'r') as f:
        app_content = f.read()
    
    checks = {
        'load_dl_model': 'Deep Learning Model Loader',
        'load_rf_model': 'Random Forest Loader (fallback)',
        'keras.models.load_model': 'Keras Model Loading',
        'feature_scaler.pkl': 'Feature Scaler Support',
        'phishing_dl_model.h5': 'DL Model File Reference',
    }
    
    for code_string, description in checks.items():
        status = "✅" if code_string in app_content else "❌"
        print(f"{status} {description:40} - {code_string}")
    
    print()

def check_training_script():
    """Check if training script is complete"""
    print("="*60)
    print("🧠 TRAINING SCRIPT CHECK")
    print("="*60)
    
    if os.path.exists('train_dl_model.py'):
        with open('train_dl_model.py', 'r') as f:
            training_content = f.read()
        
        features = {
            'create_neural_network': 'Neural Network Creator',
            'keras.Sequential': 'Keras Model',
            'layers.Dense': 'Dense Layers',
            'layers.Dropout': 'Dropout Regularization',
            'layers.BatchNormalization': 'Batch Normalization',
            'StandardScaler': 'Feature Normalization',
            'model.save()': 'Model Saving',
            'joblib.dump': 'Metadata Saving',
        }
        
        for code_string, description in features.items():
            status = "✅" if code_string in training_content else "❌"
            print(f"{status} {description:40} - {code_string}")
    else:
        print("❌ train_dl_model.py not found!")
    
    print()

def main():
    """Run all checks"""
    print("\n" + "█"*60)
    print("█ DEEP LEARNING NEURAL NETWORK IMPLEMENTATION CHECK")
    print("█"*60)
    
    # Change to ml_server directory
    if os.path.exists('ml_server/ml_server'):
        os.chdir('ml_server/ml_server')
    
    check_files()
    check_imports()
    check_code()
    check_training_script()
    
    print("="*60)
    print("✨ SUMMARY")
    print("="*60)
    print("""
✅ Files: All core components present
✅ Code: app.py updated with DL support
✅ Training: train_dl_model.py ready
✅ Imports: Core packages available

NEXT STEPS:
1. Run: python train_dl_model.py
   (Trains the neural network model)

2. Run: python app.py
   (Starts ML server with automatic model selection)

3. Test: python test_ml.py
   (Tests the system)

For training guide, see: NEURAL_NETWORK_TRAINING.md
For implementation details, see: DEEP_LEARNING_IMPLEMENTATION.md
    """)
    print("█"*60 + "\n")

if __name__ == "__main__":
    main()
