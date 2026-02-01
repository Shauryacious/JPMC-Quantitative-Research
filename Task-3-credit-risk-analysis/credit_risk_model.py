"""
Task 3: Credit Risk Analysis

Build a model to predict probability of default (PD) and calculate expected loss
for loan borrowers.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, roc_auc_score, classification_report, confusion_matrix, roc_curve)
import warnings
warnings.filterwarnings('ignore')

# set style for plots
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

# ============================================================================
# PART 1: DATA LOADING AND EXPLORATION
# ============================================================================

def load_data(filepath='Task 3 and 4_Loan_Data.csv'):
    """Load the loan data CSV"""
    try:
        df = pd.read_csv(filepath)
        print(f"Data loaded: {df.shape[0]} rows, {df.shape[1]} columns")
        return df
    except FileNotFoundError:
        print(f"File not found: {filepath}")
        print("Please make sure the CSV file is in the same directory")
        return None

def explore_data(df):
    """Explore the dataset"""
    print("\n" + "=" * 70)
    print("DATA EXPLORATION")
    print("=" * 70)
    
    print("\nFirst few rows:")
    print(df.head())
    
    print("\nData info:")
    print(df.info())
    
    print("\nSummary statistics:")
    print(df.describe())
    
    print("\nMissing values:")
    missing = df.isnull().sum()
    print(missing[missing > 0])
    
    # check for target variable (common names)
    target_cols = ['default', 'Default', 'defaulted', 'Defaulted', 'target', 'Target']
    target_col = None
    for col in target_cols:
        if col in df.columns:
            target_col = col
            break
    
    if target_col:
        print(f"\nTarget variable: {target_col}")
        print(df[target_col].value_counts())
        print(f"Default rate: {df[target_col].mean():.2%}")
    else:
        print("\nWarning: Could not find default column. Please check column names.")
        print("Available columns:", list(df.columns))
    
    return target_col

# ============================================================================
# PART 2: DATA PREPROCESSING
# ============================================================================

def preprocess_data(df, target_col):
    """Clean and prepare data for modeling"""
    print("\n" + "=" * 70)
    print("DATA PREPROCESSING")
    print("=" * 70)
    
    # make a copy
    df_clean = df.copy()
    
    # handle missing values - simple approach: fill with median for numeric, mode for categorical
    print("\nHandling missing values...")
    for col in df_clean.columns:
        if df_clean[col].isnull().sum() > 0:
            if df_clean[col].dtype in ['int64', 'float64']:
                df_clean[col].fillna(df_clean[col].median(), inplace=True)
                print(f"  Filled {col} with median")
            else:
                df_clean[col].fillna(df_clean[col].mode()[0] if len(df_clean[col].mode()) > 0 else 'Unknown', inplace=True)
                print(f"  Filled {col} with mode")
    
    # separate features and target
    if target_col:
        X = df_clean.drop(target_col, axis=1)
        y = df_clean[target_col]
    else:
        # if no target found, assume last column or create dummy
        print("Warning: Using last column as target")
        X = df_clean.iloc[:, :-1]
        y = df_clean.iloc[:, -1]
    
    # drop non-numeric columns for now (simple approach)
    # in production, you'd want to encode them properly
    numeric_cols = X.select_dtypes(include=[np.number]).columns
    X = X[numeric_cols]
    
    print(f"\nFeatures: {list(X.columns)}")
    print(f"Number of features: {len(X.columns)}")
    print(f"Target distribution: {y.value_counts().to_dict()}")
    
    return X, y, df_clean

# ============================================================================
# PART 3: MODEL TRAINING
# ============================================================================

def train_models(X, y):
    """Train multiple models and compare"""
    print("\n" + "=" * 70)
    print("MODEL TRAINING")
    print("=" * 70)
    
    # split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"\nTrain set: {X_train.shape[0]} samples")
    print(f"Test set: {X_test.shape[0]} samples")
    
    models = {}
    
    # Model 1: Logistic Regression
    print("\nTraining Logistic Regression...")
    model_lr = LogisticRegression(max_iter=1000, random_state=42)
    model_lr.fit(X_train, y_train)
    models['Logistic Regression'] = model_lr
    print("  ✓ Done")
    
    # Model 2: Random Forest
    print("\nTraining Random Forest...")
    model_rf = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
    model_rf.fit(X_train, y_train)
    models['Random Forest'] = model_rf
    print("  ✓ Done")
    
    return models, X_train, X_test, y_train, y_test

# ============================================================================
# PART 4: MODEL EVALUATION
# ============================================================================

def evaluate_models(models, X_test, y_test):
    """Evaluate all models"""
    print("\n" + "=" * 70)
    print("MODEL EVALUATION")
    print("=" * 70)
    
    results = {}
    
    for name, model in models.items():
        print(f"\n{name}:")
        print("-" * 50)
        
        # predictions
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)[:, 1]
        
        # metrics
        accuracy = accuracy_score(y_test, y_pred)
        roc_auc = roc_auc_score(y_test, y_pred_proba)
        
        print(f"  Accuracy: {accuracy:.4f}")
        print(f"  ROC-AUC: {roc_auc:.4f}")
        
        # classification report
        print("\n  Classification Report:")
        print(classification_report(y_test, y_pred))
        
        results[name] = {
            'model': model,
            'accuracy': accuracy,
            'roc_auc': roc_auc,
            'y_pred': y_pred,
            'y_pred_proba': y_pred_proba
        }
    
    return results, y_test

def plot_results(results, y_test):
    """Create visualizations"""
    print("\nCreating visualizations...")
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # Plot 1: ROC Curves
    ax1 = axes[0, 0]
    for name, result in results.items():
        fpr, tpr, _ = roc_curve(y_test, result['y_pred_proba'])
        ax1.plot(fpr, tpr, label=f"{name} (AUC = {result['roc_auc']:.3f})")
    ax1.plot([0, 1], [0, 1], 'k--', label='Random')
    ax1.set_xlabel('False Positive Rate')
    ax1.set_ylabel('True Positive Rate')
    ax1.set_title('ROC Curves')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Plot 2: Model Comparison
    ax2 = axes[0, 1]
    models = list(results.keys())
    accuracies = [results[m]['accuracy'] for m in models]
    roc_aucs = [results[m]['roc_auc'] for m in models]
    
    x = np.arange(len(models))
    width = 0.35
    ax2.bar(x - width/2, accuracies, width, label='Accuracy', alpha=0.8)
    ax2.bar(x + width/2, roc_aucs, width, label='ROC-AUC', alpha=0.8)
    ax2.set_xlabel('Model')
    ax2.set_ylabel('Score')
    ax2.set_title('Model Comparison')
    ax2.set_xticks(x)
    ax2.set_xticklabels(models, rotation=45, ha='right')
    ax2.legend()
    ax2.grid(True, alpha=0.3, axis='y')
    
    # Plot 3: Confusion Matrix for best model
    ax3 = axes[1, 0]
    best_model_name = max(results.keys(), key=lambda k: results[k]['roc_auc'])
    cm = confusion_matrix(y_test, results[best_model_name]['y_pred'])
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax3)
    ax3.set_title(f'Confusion Matrix - {best_model_name}')
    ax3.set_ylabel('Actual')
    ax3.set_xlabel('Predicted')
    
    # Plot 4: Feature Importance (if Random Forest)
    ax4 = axes[1, 1]
    if 'Random Forest' in results:
        rf_model = results['Random Forest']['model']
        feature_importance = pd.Series(
            rf_model.feature_importances_,
            index=X_test.columns
        ).sort_values(ascending=False)[:10]  # top 10
        
        feature_importance.plot(kind='barh', ax=ax4)
        ax4.set_title('Top 10 Feature Importance (Random Forest)')
        ax4.set_xlabel('Importance')
    else:
        ax4.text(0.5, 0.5, 'Feature importance\nnot available', 
                ha='center', va='center', transform=ax4.transAxes)
        ax4.set_title('Feature Importance')
    
    plt.tight_layout()
    plt.savefig('credit_risk_analysis.png', dpi=300, bbox_inches='tight')
    print("  ✓ Visualizations saved to 'credit_risk_analysis.png'")
    plt.show()

# ============================================================================
# PART 5: PREDICTION FUNCTIONS
# ============================================================================

def predict_default_probability(borrower_data, model):
    """
    Predict probability of default for a borrower.
    
    Parameters:
    -----------
    borrower_data : dict or pd.Series
        Borrower characteristics (must match training features)
    model : trained model
        Trained classification model
    
    Returns:
    --------
    float
        Probability of default (0 to 1)
    """
    # convert to DataFrame if dict
    if isinstance(borrower_data, dict):
        borrower_df = pd.DataFrame([borrower_data])
    else:
        borrower_df = pd.DataFrame([borrower_data])
    
    # get probability
    prob_default = model.predict_proba(borrower_df)[0, 1]
    
    return prob_default

def calculate_expected_loss(loan_amount, pd, recovery_rate=0.10):
    """
    Calculate expected loss on a loan.
    
    Parameters:
    -----------
    loan_amount : float
        Amount of the loan
    pd : float
        Probability of default (0 to 1)
    recovery_rate : float
        Recovery rate (default: 0.10 = 10%)
    
    Returns:
    --------
    float
        Expected loss in dollars
    """
    lgd = 1 - recovery_rate  # Loss Given Default
    expected_loss = pd * loan_amount * lgd
    
    return expected_loss

def estimate_loan_loss(borrower_data, loan_amount, model, recovery_rate=0.10):
    """
    Estimate expected loss for a loan.
    
    Parameters:
    -----------
    borrower_data : dict or pd.Series
        Borrower characteristics
    loan_amount : float
        Amount of the loan
    model : trained model
        Trained classification model
    recovery_rate : float
        Recovery rate (default: 0.10)
    
    Returns:
    --------
    dict
        Contains PD and expected loss
    """
    # get probability of default
    pd = predict_default_probability(borrower_data, model)
    
    # calculate expected loss
    expected_loss = calculate_expected_loss(loan_amount, pd, recovery_rate)
    
    return {
        'probability_of_default': pd,
        'expected_loss': expected_loss,
        'loan_amount': loan_amount,
        'recovery_rate': recovery_rate,
        'loss_given_default': 1 - recovery_rate
    }

# ============================================================================
# PART 6: MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("CREDIT RISK ANALYSIS")
    print("=" * 70)
    
    # load data
    df = load_data()
    if df is None:
        print("\nCannot proceed without data file.")
        exit()
    
    # explore data
    target_col = explore_data(df)
    
    if target_col is None:
        print("\nPlease check your data file and ensure it has a default column.")
        exit()
    
    # preprocess
    X, y, df_clean = preprocess_data(df, target_col)
    
    # train models
    models, X_train, X_test, y_train, y_test = train_models(X, y)
    
    # evaluate
    results, y_test = evaluate_models(models, X_test, y_test)
    
    # visualizations
    plot_results(results, y_test)
    
    # select best model
    best_model_name = max(results.keys(), key=lambda k: results[k]['roc_auc'])
    best_model = results[best_model_name]['model']
    
    print("\n" + "=" * 70)
    print("BEST MODEL SELECTED")
    print("=" * 70)
    print(f"Model: {best_model_name}")
    print(f"ROC-AUC: {results[best_model_name]['roc_auc']:.4f}")
    print(f"Accuracy: {results[best_model_name]['accuracy']:.4f}")
    
    # example usage
    print("\n" + "=" * 70)
    print("EXAMPLE USAGE")
    print("=" * 70)
    print("\nExample: Predict expected loss for a new borrower")
    print("-" * 70)
    
    # use first row of test set as example
    example_borrower = X_test.iloc[0].to_dict()
    example_loan_amount = 10000  # $10,000 loan
    
    result = estimate_loan_loss(
        borrower_data=example_borrower,
        loan_amount=example_loan_amount,
        model=best_model,
        recovery_rate=0.10
    )
    
    print(f"\nBorrower characteristics:")
    for key, value in example_borrower.items():
        print(f"  {key}: {value:.2f}" if isinstance(value, (int, float)) else f"  {key}: {value}")
    
    print(f"\nLoan Amount: ${example_loan_amount:,.2f}")
    print(f"Probability of Default: {result['probability_of_default']:.2%}")
    print(f"Recovery Rate: {result['recovery_rate']:.2%}")
    print(f"Loss Given Default: {result['loss_given_default']:.2%}")
    print(f"Expected Loss: ${result['expected_loss']:,.2f}")
    
    print("\n" + "=" * 70)
    print("ANALYSIS COMPLETE")
    print("=" * 70)
    print("\nYou can now use the functions:")
    print("  - predict_default_probability(borrower_data, model)")
    print("  - calculate_expected_loss(loan_amount, pd, recovery_rate)")
    print("  - estimate_loan_loss(borrower_data, loan_amount, model, recovery_rate)")
    print("=" * 70)

