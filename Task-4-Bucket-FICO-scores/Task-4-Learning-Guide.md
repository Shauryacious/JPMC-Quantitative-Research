# Task 4: Bucket FICO Scores - Complete Learning Guide

## Table of Contents
1. [Introduction to FICO Scores and Quantization](#introduction-to-fico-scores-and-quantization)
2. [Understanding the Problem](#understanding-the-problem)
3. [What is Quantization?](#what-is-quantization)
4. [Approach 1: Mean Squared Error (MSE)](#approach-1-mean-squared-error-mse)
5. [Approach 2: Log-Likelihood Maximization](#approach-2-log-likelihood-maximization)
6. [Dynamic Programming Approach](#dynamic-programming-approach)
7. [Step-by-Step Implementation](#step-by-step-implementation)
8. [Creating the Rating Map](#creating-the-rating-map)
9. [Resources and Next Steps](#resources-and-next-steps)

---

## Introduction to FICO Scores and Quantization

### What is a FICO Score?

**FICO Score** = Fair Isaac Corporation credit score
- **Range:** 300 to 850
- **Purpose:** Measures creditworthiness of a borrower
- **Usage:** Used in 90% of mortgage decisions in the US
- **Interpretation:**
  - **Higher score = Better credit** (less likely to default)
  - **Lower score = Worse credit** (more likely to default)

### Why Do We Need Bucketing?

**The Problem:**
- FICO scores are continuous (300, 301, 302, ..., 850)
- Some ML models need **categorical data** (buckets/groups)
- Too many categories = overfitting, hard to interpret
- Need to group similar scores together

**The Solution:**
- **Quantization:** Convert continuous FICO scores into discrete buckets
- Example: Instead of 550 individual scores, create 10 buckets
  - Bucket 1: 300-400 (worst credit)
  - Bucket 2: 401-500
  - ...
  - Bucket 10: 801-850 (best credit)

### Business Context

**The Scenario:**
- Team wants to predict mortgage defaults using FICO scores
- Model architecture requires categorical inputs
- Need a general method that works for future datasets
- Want optimal bucket boundaries that best summarize the data

**Your Task:**
- Find best way to bucket FICO scores
- Create rating map (lower rating = better credit)
- Optimize bucket boundaries using statistical methods

---

## Understanding the Problem

### What We Need to Build

1. **Bucket Boundary Finder**
   - Input: FICO scores, number of buckets
   - Output: Optimal boundaries (e.g., [300, 450, 600, 750, 850])

2. **Rating Map Function**
   - Input: FICO score
   - Output: Rating (1 = best, higher = worse)
   - Lower rating = better credit score

3. **Optimization Methods**
   - **MSE Approach:** Minimize approximation error
   - **Log-Likelihood Approach:** Maximize predictive power for defaults

### Key Requirements

- **General approach:** Works for any dataset
- **Optimal boundaries:** Best way to split the data
- **Rating system:** Lower rating = better credit
- **Consider defaults:** Buckets should reflect default probability

---

## What is Quantization?

### Definition

**Quantization** = Converting continuous values into discrete categories

**Example:**
- **Continuous:** FICO scores 300, 301, 302, ..., 850 (551 possible values)
- **Quantized:** 10 buckets (10 categories)

### Why Quantize?

1. **Model Requirements:** Some models need categorical data
2. **Interpretability:** Easier to understand "Bucket 3" than "FICO 647"
3. **Reduced Complexity:** Fewer categories = simpler model
4. **Business Rules:** Can create policies based on buckets

### The Challenge

**How do we choose boundaries?**

**Bad approach:** Equal-width buckets
- Bucket 1: 300-355
- Bucket 2: 356-410
- ...
- Problem: Ignores data distribution and default patterns

**Good approach:** Data-driven optimization
- Consider how scores are distributed
- Consider default rates in each range
- Optimize boundaries to minimize error or maximize predictive power

---

## Approach 1: Mean Squared Error (MSE)

### The Idea

**Treat as approximation problem:**
- Each bucket gets a representative value (e.g., mean FICO in bucket)
- Minimize squared error between actual FICO and bucket representative

### The Formula

For each bucket, we want to minimize:

```
MSE = Σ (FICO_i - bucket_representative)²
```

Where:
- `FICO_i` = actual FICO score of borrower i
- `bucket_representative` = representative value for that bucket (usually mean)

### How It Works

1. **Start with boundaries:** e.g., [300, 450, 600, 750, 850]
2. **Assign scores to buckets:** Each score goes to its bucket
3. **Calculate representative:** Mean FICO in each bucket
4. **Calculate error:** Sum of squared differences
5. **Optimize:** Adjust boundaries to minimize total error

### Example

**Bucket boundaries:** [300, 500, 700, 850]

**Bucket 1 (300-500):**
- Scores: [350, 400, 450, 480]
- Representative: (350+400+450+480)/4 = 420
- Error: (350-420)² + (400-420)² + (450-420)² + (480-420)² = 4900 + 400 + 900 + 3600 = 9800

**Repeat for all buckets, sum errors, minimize total**

### Pros and Cons

**Pros:**
- Simple to understand
- Fast to compute
- Good for approximation

**Cons:**
- Doesn't consider default information
- May not optimize for prediction

---

## Approach 2: Log-Likelihood Maximization

### The Idea

**Maximize predictive power for defaults:**
- Consider how well buckets separate defaulters from non-defaulters
- Optimize boundaries to maximize likelihood of observed defaults

### The Formula

Maximize:

```
L = Σ [ki × log(pi) + (ni - ki) × log(1 - pi) - penalty]
```

Where:
- `bi` = bucket boundaries
- `ni` = number of records in bucket i
- `ki` = number of defaults in bucket i
- `pi` = ki / ni = probability of default in bucket i
- `penalty` = penalty for rough discretization

### How It Works

1. **Create buckets** with boundaries
2. **Count defaults** in each bucket
3. **Calculate PD** (probability of default) for each bucket
4. **Calculate log-likelihood** based on observed defaults
5. **Optimize boundaries** to maximize likelihood

### Why This is Better

- **Considers defaults:** Uses actual default information
- **Better prediction:** Optimizes for what we care about (default prediction)
- **Handles imbalance:** Works well even if defaults are rare

### Example

**Bucket 1 (300-500):**
- 100 borrowers, 30 defaults
- PD = 30/100 = 0.30
- Contribution: 30×log(0.30) + 70×log(0.70) = -68.4

**Bucket 2 (501-700):**
- 200 borrowers, 10 defaults
- PD = 10/200 = 0.05
- Contribution: 10×log(0.05) + 190×log(0.95) = -45.2

**Total likelihood = sum of all bucket contributions**

### Dynamic Programming Solution

**The Challenge:** Finding optimal boundaries is computationally expensive

**The Solution:** Dynamic Programming
- Break problem into subproblems
- Solve incrementally
- Example: Split into two ranges (0-600 and 600-850), optimize each separately

**How it works:**
1. For each possible split point, calculate optimal buckets for left and right
2. Combine solutions
3. Choose split that gives best overall result

---

## Dynamic Programming Approach

### What is Dynamic Programming?

**Dynamic Programming (DP)** = Solving complex problems by breaking them into simpler subproblems

**Key idea:** 
- Solve subproblems once
- Store results
- Reuse results to solve larger problems

### DP for Bucketing

**Problem:** Find optimal k buckets for FICO scores

**Subproblem:** Find optimal j buckets for scores in range [start, end]

**Algorithm:**
```
1. For each possible number of buckets (1 to k):
   a. For each possible split point:
      - Solve left subproblem (buckets for left range)
      - Solve right subproblem (buckets for right range)
      - Combine solutions
   b. Choose best split
2. Return optimal boundaries
```

### Example: 5 Buckets

**Step 1:** Try splitting at 600
- Left: Optimal 2 buckets for 300-600
- Right: Optimal 3 buckets for 600-850
- Calculate total score

**Step 2:** Try splitting at 550
- Left: Optimal 2 buckets for 300-550
- Right: Optimal 3 buckets for 550-850
- Calculate total score

**Step 3:** Choose split with best score

**Step 4:** Recursively solve subproblems

### Implementation Strategy

1. **Base case:** 1 bucket = entire range
2. **Recursive case:** Try all splits, choose best
3. **Memoization:** Store results to avoid recomputation
4. **Backtracking:** Reconstruct optimal boundaries

---

## Step-by-Step Implementation

### Phase 1: Data Preparation

```python
# Load data
df = pd.read_csv('Task 3 and 4_Loan_Data.csv')

# Extract FICO scores and defaults
fico_scores = df['fico_score'].values
defaults = df['default'].values

# Sort by FICO score
sorted_indices = np.argsort(fico_scores)
fico_sorted = fico_scores[sorted_indices]
defaults_sorted = defaults[sorted_indices]
```

### Phase 2: MSE-Based Bucketing

```python
def bucket_mse(fico_scores, n_buckets):
    """
    Find optimal bucket boundaries using MSE minimization.
    """
    # Sort scores
    sorted_scores = np.sort(fico_scores)
    
    # Use quantiles for initial boundaries
    boundaries = np.quantile(sorted_scores, np.linspace(0, 1, n_buckets + 1))
    
    # Optimize boundaries (simplified - could use optimization algorithm)
    # For each boundary, try small adjustments and see if MSE improves
    
    return boundaries
```

### Phase 3: Log-Likelihood Bucketing (DP)

```python
def bucket_loglikelihood(fico_scores, defaults, n_buckets):
    """
    Find optimal bucket boundaries using log-likelihood maximization with DP.
    """
    # Sort by FICO
    sorted_indices = np.argsort(fico_scores)
    fico_sorted = fico_scores[sorted_indices]
    defaults_sorted = defaults[sorted_indices]
    
    # DP table: dp[i][j] = best score for i buckets in range [0, j]
    # Fill table bottom-up
    
    # Reconstruct boundaries from DP table
    
    return boundaries
```

### Phase 4: Rating Map Function

```python
def fico_to_rating(fico_score, boundaries):
    """
    Map FICO score to rating (lower = better credit).
    
    Parameters:
    -----------
    fico_score : float
        FICO score (300-850)
    boundaries : list
        Bucket boundaries (e.g., [300, 450, 600, 750, 850])
    
    Returns:
    --------
    int
        Rating (1 = best, higher = worse)
    """
    # Find which bucket the score belongs to
    for i in range(len(boundaries) - 1):
        if boundaries[i] <= fico_score < boundaries[i + 1]:
            return i + 1
    
    # Handle edge case (score at max boundary)
    if fico_score >= boundaries[-1]:
        return len(boundaries) - 1
    
    return 1
```

### Phase 5: Evaluation

```python
def evaluate_buckets(fico_scores, defaults, boundaries):
    """
    Evaluate bucket quality.
    """
    ratings = [fico_to_rating(score, boundaries) for score in fico_scores]
    
    # Calculate PD for each bucket
    bucket_pd = {}
    for rating in set(ratings):
        mask = np.array(ratings) == rating
        bucket_pd[rating] = defaults[mask].mean()
    
    return bucket_pd
```

---

## Creating the Rating Map

### Rating System

**Lower rating = Better credit**

**Example with 5 buckets:**
- **Rating 1:** FICO 750-850 (best credit, lowest default risk)
- **Rating 2:** FICO 650-749 (good credit)
- **Rating 3:** FICO 550-649 (fair credit)
- **Rating 4:** FICO 450-549 (poor credit)
- **Rating 5:** FICO 300-449 (worst credit, highest default risk)

### Implementation

```python
def create_rating_map(boundaries):
    """
    Create a mapping function and display rating map.
    """
    print("FICO Score Rating Map:")
    print("-" * 50)
    
    for i in range(len(boundaries) - 1):
        rating = i + 1
        lower = boundaries[i]
        upper = boundaries[i + 1]
        print(f"Rating {rating}: FICO {lower:.0f} - {upper:.0f}")
    
    return lambda score: fico_to_rating(score, boundaries)
```

---

## Resources and Next Steps

### Key Concepts

1. **Quantization:** Converting continuous to discrete
2. **Optimization:** Finding best boundaries
3. **Dynamic Programming:** Efficient algorithm design
4. **Log-Likelihood:** Statistical measure of fit

### Implementation Tips

1. **Start simple:** Implement equal-width buckets first
2. **Add MSE:** Implement MSE minimization
3. **Add log-likelihood:** Implement log-likelihood maximization
4. **Optimize:** Use DP for efficient computation
5. **Validate:** Check that buckets make sense (PD increases as rating increases)

### Evaluation Criteria

Good buckets should:
- **Separate defaults:** Different PDs in different buckets
- **Be interpretable:** Make business sense
- **Be stable:** Work on new data
- **Cover range:** Include all possible FICO scores

### Questions to Consider

1. How many buckets is optimal? (Too few = less granular, too many = overfitting)
2. Should buckets have equal width or equal population?
3. How do you handle edge cases (scores at boundaries)?
4. How do you validate bucket quality?

---

## Conclusion

This task teaches you:
- **Quantization:** Converting continuous to categorical
- **Optimization:** Finding optimal boundaries
- **Dynamic Programming:** Efficient algorithm design
- **Statistical Methods:** MSE and log-likelihood

**Remember:**
- Lower rating = better credit (counterintuitive but required)
- Consider both data distribution and default patterns
- Use DP for efficient computation
- Validate that buckets make business sense

Good luck! 🚀

