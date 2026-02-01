# Task 3: Credit Risk Analysis - Complete Learning Guide

## Table of Contents
1. [Introduction to Credit Risk](#introduction-to-credit-risk)
2. [Understanding the Problem](#understanding-the-problem)
3. [Key Concepts](#key-concepts)
4. [The Data](#the-data)
5. [Modeling Approaches](#modeling-approaches)
6. [Step-by-Step Implementation](#step-by-step-implementation)
7. [Expected Loss Calculation](#expected-loss-calculation)
8. [Model Evaluation](#model-evaluation)
9. [Resources and Next Steps](#resources-and-next-steps)

---

## Introduction to Credit Risk

### What is Credit Risk?

**Credit risk** is the possibility that a borrower will fail to repay a loan or meet their contractual obligations. In banking, this is one of the most important risks to manage.

### Why Does It Matter?

- **Banks lend money** to make profit (interest income)
- **But borrowers might default** (stop paying)
- **Banks need to predict defaults** to:
  - Set aside enough capital to cover losses
  - Price loans appropriately (higher risk = higher interest)
  - Decide who to lend to (approve/reject applications)

### The Business Context

**The Scenario:**
- Retail banking arm is seeing higher default rates than expected
- Need to predict which loans will default
- Need to estimate expected losses
- Set aside capital (reserves) to cover potential losses

**Your Role:**
- Build a predictive model
- Estimate Probability of Default (PD)
- Calculate Expected Loss (EL)
- Help the risk team make better decisions

---

## Understanding the Problem

### What We Need to Build

1. **Probability of Default (PD) Model**
   - Takes borrower characteristics as input
   - Outputs probability (0 to 1) that borrower will default
   - Example: PD = 0.15 means 15% chance of default

2. **Expected Loss (EL) Function**
   - Takes loan properties (including PD)
   - Outputs expected loss in dollars
   - Formula: EL = PD × Loan Amount × (1 - Recovery Rate)

### Key Terms

**Default:** When a borrower stops making required loan payments

**Probability of Default (PD):** The likelihood (0-100%) that a borrower will default

**Recovery Rate:** Percentage of loan amount recovered after default (e.g., 10% = recover $10 for every $100 defaulted)

**Loss Given Default (LGD):** Percentage lost after default = 1 - Recovery Rate
- If Recovery Rate = 10%, then LGD = 90%

**Expected Loss (EL):** Average loss expected on a loan
- EL = PD × Loan Amount × LGD
- Example: PD = 20%, Loan = $10,000, LGD = 90%
- EL = 0.20 × $10,000 × 0.90 = $1,800

---

## Key Concepts

### 1. Supervised Learning

**What it is:** Learning from labeled data (we know which borrowers defaulted)

**In this task:**
- **Features (X):** Borrower characteristics (income, loans outstanding, etc.)
- **Target (y):** Whether borrower defaulted (1 = defaulted, 0 = did not default)
- **Goal:** Learn pattern from historical data to predict future defaults

### 2. Classification Problem

**What it is:** Predicting which category something belongs to

**In this task:**
- **Binary classification:** Default (1) or No Default (0)
- **But we want probability:** Not just yes/no, but "how likely"
- **Output:** Probability between 0 and 1

### 3. Feature Selection

**What it is:** Choosing which borrower characteristics to use in the model

**Why it matters:**
- Not all features are useful
- Some features might be redundant
- Too many features can cause overfitting

**Common features in credit risk:**
- Income
- Total loans outstanding
- Credit history
- Employment status
- Age
- Loan amount
- Debt-to-income ratio

### 4. Model Training

**Process:**
1. Split data into training set (to learn) and test set (to validate)
2. Train model on training set
3. Evaluate on test set
4. Use model to predict on new loans

### 5. Model Evaluation Metrics

**For classification problems:**
- **Accuracy:** % of correct predictions
- **Precision:** Of predicted defaults, how many actually defaulted?
- **Recall:** Of actual defaults, how many did we catch?
- **ROC-AUC:** Overall model performance (0.5 = random, 1.0 = perfect)
- **Confusion Matrix:** Shows true/false positives/negatives

---

## The Data

### Expected Data Structure

The loan data should contain:
- **Borrower characteristics:**
  - Income
  - Total loans outstanding
  - Other metrics (age, employment, etc.)
- **Target variable:**
  - Default indicator (1 = defaulted, 0 = did not default)

### Data Exploration Steps

1. **Load and inspect data**
   - Check shape, columns, data types
   - Look for missing values
   - Understand what each column means

2. **Exploratory Data Analysis (EDA)**
   - Summary statistics
   - Distribution of features
   - Relationship between features and default
   - Visualizations

3. **Data Cleaning**
   - Handle missing values
   - Handle outliers
   - Encode categorical variables (if any)

4. **Feature Engineering**
   - Create new features if helpful
   - Normalize/scale features if needed
   - Select relevant features

---

## Modeling Approaches

### Option 1: Logistic Regression

**What it is:** Linear model that outputs probabilities

**Pros:**
- Simple and interpretable
- Fast to train
- Good baseline model
- Can see which features matter most

**Cons:**
- Assumes linear relationships
- May not capture complex patterns

**When to use:** Good starting point, baseline model

### Option 2: Decision Tree

**What it is:** Tree-based model that splits data based on feature values

**Pros:**
- Easy to interpret (can visualize the tree)
- Handles non-linear relationships
- No assumptions about data distribution

**Cons:**
- Can overfit easily
- Sensitive to small data changes

**When to use:** When you need interpretability

### Option 3: Random Forest

**What it is:** Multiple decision trees combined (ensemble method)

**Pros:**
- More robust than single tree
- Handles non-linear relationships well
- Good performance
- Feature importance scores

**Cons:**
- Less interpretable than single tree
- More complex

**When to use:** When you want better performance than single tree

### Option 4: Gradient Boosting (XGBoost, LightGBM)

**What it is:** Advanced ensemble method that builds trees sequentially

**Pros:**
- Often best performance
- Handles complex patterns
- Good for structured data

**Cons:**
- More complex
- Harder to interpret
- More hyperparameters to tune

**When to use:** When you need best possible performance

### Recommendation

**Start simple, then improve:**
1. **Logistic Regression** - Baseline
2. **Random Forest** - Better performance
3. **Compare both** - See which works better

---

## Step-by-Step Implementation

### Phase 1: Data Loading and Exploration

```python
# 1. Load data
import pandas as pd
df = pd.read_csv('Task 3 and 4_Loan_Data.csv')

# 2. Explore
print(df.head())
print(df.info())
print(df.describe())
print(df.isnull().sum())

# 3. Check target variable
print(df['default'].value_counts())  # or whatever the default column is called
```

### Phase 2: Data Preprocessing

```python
# 1. Handle missing values
# Option A: Drop rows with missing values
df = df.dropna()

# Option B: Fill missing values
df = df.fillna(df.mean())  # for numeric
df = df.fillna(df.mode()[0])  # for categorical

# 2. Separate features and target
X = df.drop('default', axis=1)  # features
y = df['default']  # target

# 3. Encode categorical variables (if any)
from sklearn.preprocessing import LabelEncoder
# ... encode if needed

# 4. Split into train/test
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
```

### Phase 3: Model Training

```python
# Option 1: Logistic Regression
from sklearn.linear_model import LogisticRegression
model_lr = LogisticRegression()
model_lr.fit(X_train, y_train)

# Option 2: Random Forest
from sklearn.ensemble import RandomForestClassifier
model_rf = RandomForestClassifier(n_estimators=100, random_state=42)
model_rf.fit(X_train, y_train)
```

### Phase 4: Model Evaluation

```python
from sklearn.metrics import accuracy_score, roc_auc_score, classification_report

# Predictions
y_pred_lr = model_lr.predict(X_test)
y_pred_proba_lr = model_lr.predict_proba(X_test)[:, 1]

# Metrics
print("Logistic Regression:")
print(f"Accuracy: {accuracy_score(y_test, y_pred_lr)}")
print(f"ROC-AUC: {roc_auc_score(y_test, y_pred_proba_lr)}")
print(classification_report(y_test, y_pred_lr))
```

### Phase 5: Create Prediction Function

```python
def predict_default_probability(borrower_data, model):
    """
    Predict probability of default for a borrower.
    
    Parameters:
    -----------
    borrower_data : dict or pd.Series
        Borrower characteristics
    model : trained model
        Trained classification model
    
    Returns:
    --------
    float
        Probability of default (0 to 1)
    """
    # Convert to DataFrame if dict
    if isinstance(borrower_data, dict):
        borrower_data = pd.DataFrame([borrower_data])
    
    # Get probability
    prob_default = model.predict_proba(borrower_data)[0, 1]
    
    return prob_default
```

### Phase 6: Expected Loss Function

```python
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

# Combined function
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
    # Get probability of default
    pd = predict_default_probability(borrower_data, model)
    
    # Calculate expected loss
    expected_loss = calculate_expected_loss(loan_amount, pd, recovery_rate)
    
    return {
        'probability_of_default': pd,
        'expected_loss': expected_loss,
        'loan_amount': loan_amount
    }
```

---

## Expected Loss Calculation

### The Formula

```
Expected Loss (EL) = Probability of Default (PD) × Loan Amount × Loss Given Default (LGD)

Where:
- PD = Probability borrower will default (0 to 1)
- Loan Amount = Size of the loan
- LGD = 1 - Recovery Rate
- Recovery Rate = 10% (given in task)
- Therefore: LGD = 90% = 0.90
```

### Example Calculation

**Scenario:**
- Loan Amount: $10,000
- PD (from model): 0.25 (25% chance of default)
- Recovery Rate: 10%
- LGD: 90%

**Calculation:**
```
EL = 0.25 × $10,000 × 0.90
EL = $2,250
```

**Interpretation:**
- On average, we expect to lose $2,250 on this loan
- Bank should set aside $2,250 as capital reserve

### Why This Matters

**Capital Reserves:**
- Banks must hold capital to cover expected losses
- Too little capital = risk of insolvency
- Too much capital = inefficient use of money
- Accurate EL estimates = right amount of capital

---

## Model Evaluation

### Key Metrics

1. **Accuracy**
   - % of correct predictions
   - Can be misleading if data is imbalanced

2. **ROC-AUC Score**
   - Measures how well model distinguishes defaults from non-defaults
   - Range: 0.5 (random) to 1.0 (perfect)
   - Good: > 0.7, Excellent: > 0.8

3. **Precision and Recall**
   - **Precision:** Of predicted defaults, how many actually defaulted?
   - **Recall:** Of actual defaults, how many did we catch?
   - Trade-off: Higher precision = lower recall (and vice versa)

4. **Confusion Matrix**
   - Shows true positives, false positives, true negatives, false negatives
   - Helps understand model errors

### Visualizations

1. **ROC Curve:** Shows model performance at different thresholds
2. **Feature Importance:** Which features matter most?
3. **Prediction Distribution:** How are probabilities distributed?

---

## Resources and Next Steps

### Key Libraries

```python
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, roc_auc_score, classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
```

### Learning Resources

1. **Scikit-learn Documentation:** https://scikit-learn.org/
2. **Credit Risk Modeling:** Search for "credit risk modeling Python"
3. **Machine Learning Basics:** Understanding supervised learning

### Next Steps After Building Model

1. **Feature Engineering:** Create new features that might help
2. **Hyperparameter Tuning:** Optimize model parameters
3. **Model Comparison:** Try multiple models and compare
4. **Validation:** Test on hold-out data
5. **Deployment:** Integrate into production system

### Questions to Consider

1. Which features are most predictive of default?
2. How does the model perform on different borrower segments?
3. What's the optimal threshold for classifying defaults?
4. How sensitive is expected loss to changes in recovery rate?
5. How would you explain the model to non-technical stakeholders?

---

## Conclusion

This task teaches you:
- **Machine learning for finance:** Applying ML to real business problems
- **Credit risk modeling:** Industry-standard approach to risk management
- **Expected loss calculation:** Critical for capital planning
- **Model evaluation:** How to assess model quality

**Remember:**
- Start simple (logistic regression)
- Then improve (random forest, etc.)
- Always evaluate your models
- Understand the business context
- Focus on interpretability and accuracy

Good luck! 🚀

