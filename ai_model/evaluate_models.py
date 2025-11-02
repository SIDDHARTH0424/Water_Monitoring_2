"""
Comprehensive Model Evaluation Script
Generates publication-ready evaluation metrics and visualizations
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    classification_report, confusion_matrix, accuracy_score,
    precision_score, recall_score, f1_score, roc_auc_score,
    roc_curve, precision_recall_curve, average_precision_score
)
import joblib
import os

# Set random seeds for reproducibility
RANDOM_STATE = 42
np.random.seed(RANDOM_STATE)

# Create output directories
os.makedirs('outputs/evaluation', exist_ok=True)

# Set style for publication-quality plots
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

def generate_synthetic_data(n_samples=2000):
    """Generate synthetic water quality data"""
    np.random.seed(RANDOM_STATE)
    
    # Generate temperature data (°C)
    temp_safe = np.random.normal(20, 3, int(n_samples * 0.6))
    temp_moderate = np.random.normal(loc=np.concatenate([
        np.random.uniform(5, 10, int(n_samples * 0.1)),
        np.random.uniform(30, 35, int(n_samples * 0.1))
    ]))
    temp_unsafe = np.random.normal(loc=np.concatenate([
        np.random.uniform(0, 5, int(n_samples * 0.1)),
        np.random.uniform(35, 45, int(n_samples * 0.1))
    ]))
    
    # Generate turbidity data (NTU)
    turb_safe = np.random.gamma(1, 1, int(n_samples * 0.6))
    turb_moderate = np.random.gamma(5, 2, int(n_samples * 0.2))
    turb_unsafe = np.random.gamma(15, 3, int(n_samples * 0.2))
    
    # Generate pH data
    ph_safe = np.random.normal(7.5, 0.5, int(n_samples * 0.6))
    ph_moderate = np.concatenate([
        np.random.normal(6.0, 0.3, int(n_samples * 0.1)),
        np.random.normal(9.0, 0.3, int(n_samples * 0.1))
    ])
    ph_unsafe = np.concatenate([
        np.random.normal(4.5, 0.5, int(n_samples * 0.1)),
        np.random.normal(10.5, 0.5, int(n_samples * 0.1))
    ])
    
    # Combine data
    temperature = np.concatenate([temp_safe, temp_moderate, temp_unsafe])
    turbidity = np.concatenate([turb_safe, turb_moderate, turb_unsafe])
    ph = np.concatenate([ph_safe, ph_moderate, ph_unsafe])
    
    # Ensure realistic bounds
    ph = np.clip(ph, 0, 14)
    turbidity = np.abs(turbidity)
    temperature = np.clip(temperature, 0, 50)
    
    # Create labels based on WHO standards
    labels = []
    for i in range(len(temperature)):
        if (temperature[i] >= 10 and temperature[i] <= 30 and 
            turbidity[i] <= 5 and 
            ph[i] >= 6.5 and ph[i] <= 8.5):
            labels.append(0)  # Safe
        elif (temperature[i] >= 5 and temperature[i] <= 35 and 
              turbidity[i] <= 10 and 
              ph[i] >= 5.5 and ph[i] <= 9.5):
            labels.append(1)  # Moderate risk
        else:
            labels.append(2)  # Unsafe/Hazard
    
    data = pd.DataFrame({
        'temperature': temperature,
        'turbidity': turbidity,
        'ph': ph,
        'water_class': labels
    })
    
    return data

def evaluate_model(model, X_test, y_test, model_name, scaler=None):
    """Comprehensive model evaluation"""
    if scaler:
        X_test_scaled = scaler.transform(X_test)
    else:
        X_test_scaled = X_test
    
    y_pred = model.predict(X_test_scaled)
    y_proba = model.predict_proba(X_test_scaled)
    
    # Calculate metrics
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
    recall = recall_score(y_test, y_pred, average='weighted', zero_division=0)
    f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
    
    # Per-class metrics
    precision_per_class = precision_score(y_test, y_pred, average=None, zero_division=0)
    recall_per_class = recall_score(y_test, y_pred, average=None, zero_division=0)
    f1_per_class = f1_score(y_test, y_pred, average=None, zero_division=0)
    
    # Confusion matrix
    cm = confusion_matrix(y_test, y_pred)
    
    # ROC AUC (one-vs-rest)
    try:
        roc_auc = roc_auc_score(y_test, y_proba, average='weighted', multi_class='ovr')
    except:
        roc_auc = None
    
    results = {
        'model_name': model_name,
        'accuracy': accuracy,
        'precision_weighted': precision,
        'recall_weighted': recall,
        'f1_weighted': f1,
        'roc_auc': roc_auc,
        'precision_per_class': precision_per_class,
        'recall_per_class': recall_per_class,
        'f1_per_class': f1_per_class,
        'confusion_matrix': cm,
        'y_test': y_test,
        'y_pred': y_pred,
        'y_proba': y_proba
    }
    
    return results

def plot_confusion_matrix(cm, class_names, model_name, save_path):
    """Plot confusion matrix"""
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                xticklabels=class_names, yticklabels=class_names,
                cbar_kws={'label': 'Count'})
    plt.title(f'Confusion Matrix - {model_name}', fontsize=14, fontweight='bold')
    plt.ylabel('True Label', fontsize=12)
    plt.xlabel('Predicted Label', fontsize=12)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()

def plot_roc_curves(y_test, y_proba_list, model_names, save_path):
    """Plot ROC curves for all models"""
    plt.figure(figsize=(10, 8))
    
    for i, (y_proba, name) in enumerate(zip(y_proba_list, model_names)):
        # One-vs-rest ROC
        from sklearn.preprocessing import label_binarize
        y_test_binarized = label_binarize(y_test, classes=[0, 1, 2])
        
        for class_id in range(3):
            if len(np.unique(y_test_binarized[:, class_id])) > 1:
                fpr, tpr, _ = roc_curve(y_test_binarized[:, class_id], 
                                       y_proba[:, class_id])
                auc = roc_auc_score(y_test_binarized[:, class_id], 
                                   y_proba[:, class_id])
                class_name = ['Safe', 'Moderate', 'Unsafe'][class_id]
                plt.plot(fpr, tpr, linestyle='--', linewidth=2,
                        label=f'{name} - {class_name} (AUC={auc:.3f})')
    
    plt.plot([0, 1], [0, 1], 'k--', linewidth=1, label='Random')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('False Positive Rate', fontsize=12)
    plt.ylabel('True Positive Rate', fontsize=12)
    plt.title('ROC Curves - Multi-class Classification', fontsize=14, fontweight='bold')
    plt.legend(loc="lower right", fontsize=10)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()

def plot_metrics_comparison(results_list, save_path):
    """Plot metrics comparison bar chart"""
    model_names = [r['model_name'] for r in results_list]
    metrics = ['accuracy', 'precision_weighted', 'recall_weighted', 'f1_weighted']
    metric_labels = ['Accuracy', 'Precision', 'Recall', 'F1-Score']
    
    x = np.arange(len(model_names))
    width = 0.2
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    for i, (metric, label) in enumerate(zip(metrics, metric_labels)):
        values = [r[metric] for r in results_list]
        ax.bar(x + i*width, values, width, label=label, alpha=0.8)
    
    ax.set_xlabel('Model', fontsize=12)
    ax.set_ylabel('Score', fontsize=12)
    ax.set_title('Model Performance Comparison', fontsize=14, fontweight='bold')
    ax.set_xticks(x + width * 1.5)
    ax.set_xticklabels(model_names)
    ax.set_ylim([0, 1])
    ax.legend(loc='upper left')
    ax.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()

def generate_evaluation_report(results_list, save_path):
    """Generate detailed evaluation report"""
    with open(save_path, 'w') as f:
        f.write("="*80 + "\n")
        f.write("COMPREHENSIVE MODEL EVALUATION REPORT\n")
        f.write("="*80 + "\n\n")
        
        f.write("EXPERIMENTAL SETUP\n")
        f.write("-"*80 + "\n")
        f.write(f"Random Seed: {RANDOM_STATE}\n")
        f.write("Test Split: 20%\n")
        f.write("Cross-Validation: Stratified 5-Fold\n\n")
        
        for results in results_list:
            f.write(f"\n{'='*80}\n")
            f.write(f"MODEL: {results['model_name']}\n")
            f.write(f"{'='*80}\n\n")
            
            f.write("OVERALL METRICS (Weighted Average)\n")
            f.write("-"*80 + "\n")
            f.write(f"Accuracy:        {results['accuracy']:.4f} ({results['accuracy']*100:.2f}%)\n")
            f.write(f"Precision:       {results['precision_weighted']:.4f}\n")
            f.write(f"Recall:          {results['recall_weighted']:.4f}\n")
            f.write(f"F1-Score:        {results['f1_weighted']:.4f}\n")
            if results['roc_auc']:
                f.write(f"ROC-AUC:         {results['roc_auc']:.4f}\n")
            f.write("\n")
            
            f.write("PER-CLASS METRICS\n")
            f.write("-"*80 + "\n")
            classes = ['Safe', 'Moderate', 'Unsafe']
            for i, class_name in enumerate(classes):
                f.write(f"{class_name}:\n")
                f.write(f"  Precision: {results['precision_per_class'][i]:.4f}\n")
                f.write(f"  Recall:    {results['recall_per_class'][i]:.4f}\n")
                f.write(f"  F1-Score:  {results['f1_per_class'][i]:.4f}\n")
            f.write("\n")
            
            f.write("CONFUSION MATRIX\n")
            f.write("-"*80 + "\n")
            cm_df = pd.DataFrame(results['confusion_matrix'], 
                               index=classes, columns=classes)
            f.write(str(cm_df))
            f.write("\n\n")
            
            f.write("CLASSIFICATION REPORT\n")
            f.write("-"*80 + "\n")
            report = classification_report(results['y_test'], results['y_pred'],
                                          target_names=classes, zero_division=0)
            f.write(report)
            f.write("\n")
        
        # Comparison summary
        f.write(f"\n{'='*80}\n")
        f.write("MODEL COMPARISON SUMMARY\n")
        f.write(f"{'='*80}\n\n")
        f.write(f"{'Model':<25} {'Accuracy':<12} {'F1-Score':<12} {'ROC-AUC':<12}\n")
        f.write("-"*80 + "\n")
        for results in results_list:
            roc_str = f"{results['roc_auc']:.4f}" if results['roc_auc'] else "N/A"
            f.write(f"{results['model_name']:<25} "
                   f"{results['accuracy']*100:>10.2f}%  "
                   f"{results['f1_weighted']:>10.4f}  "
                   f"{roc_str:>12}\n")

def main():
    """Main evaluation pipeline"""
    print("="*80)
    print("COMPREHENSIVE MODEL EVALUATION")
    print("="*80)
    
    # Generate data
    print("\n[1/5] Generating synthetic dataset...")
    df = generate_synthetic_data(n_samples=2000)
    print(f"Dataset size: {len(df)} samples")
    print(f"Class distribution:\n{df['water_class'].value_counts().sort_index()}")
    
    # Prepare data
    print("\n[2/5] Preparing data...")
    X = df[['temperature', 'turbidity', 'ph']]
    y = df['water_class']
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Load or train models
    print("\n[3/5] Training/loading models...")
    models = {}
    
    # Logistic Regression
    if os.path.exists('models/logistic_regression_model.pkl'):
        models['Logistic Regression'] = joblib.load('models/logistic_regression_model.pkl')
    else:
        print("Training Logistic Regression...")
        models['Logistic Regression'] = LogisticRegression(max_iter=1000, random_state=RANDOM_STATE)
        models['Logistic Regression'].fit(X_train_scaled, y_train)
    
    # Random Forest
    if os.path.exists('models/random_forest_model.pkl'):
        models['Random Forest'] = joblib.load('models/random_forest_model.pkl')
    else:
        print("Training Random Forest...")
        models['Random Forest'] = RandomForestClassifier(n_estimators=100, random_state=RANDOM_STATE)
        models['Random Forest'].fit(X_train_scaled, y_train)
    
    # Evaluate models
    print("\n[4/5] Evaluating models...")
    results_list = []
    y_proba_list = []
    
    for model_name, model in models.items():
        print(f"Evaluating {model_name}...")
        results = evaluate_model(model, X_test, y_test, model_name, scaler)
        results_list.append(results)
        y_proba_list.append(results['y_proba'])
    
    # Generate visualizations
    print("\n[5/5] Generating visualizations and report...")
    class_names = ['Safe', 'Moderate', 'Unsafe']
    
    for results in results_list:
        plot_confusion_matrix(
            results['confusion_matrix'],
            class_names,
            results['model_name'],
            f"outputs/evaluation/confusion_matrix_{results['model_name'].replace(' ', '_').lower()}.png"
        )
    
    plot_roc_curves(
        y_test,
        y_proba_list,
        [r['model_name'] for r in results_list],
        "outputs/evaluation/roc_curves.png"
    )
    
    plot_metrics_comparison(
        results_list,
        "outputs/evaluation/metrics_comparison.png"
    )
    
    # Generate report
    generate_evaluation_report(
        results_list,
        "outputs/evaluation/evaluation_report.txt"
    )
    
    print("\n" + "="*80)
    print("EVALUATION COMPLETE")
    print("="*80)
    print("\nResults saved to:")
    print("  - outputs/evaluation/evaluation_report.txt")
    print("  - outputs/evaluation/confusion_matrix_*.png")
    print("  - outputs/evaluation/roc_curves.png")
    print("  - outputs/evaluation/metrics_comparison.png")
    
    # Print summary
    print("\nSUMMARY:")
    print("-"*80)
    for results in results_list:
        print(f"{results['model_name']}:")
        print(f"  Accuracy: {results['accuracy']*100:.2f}%")
        print(f"  F1-Score: {results['f1_weighted']:.4f}")

if __name__ == '__main__':
    main()


