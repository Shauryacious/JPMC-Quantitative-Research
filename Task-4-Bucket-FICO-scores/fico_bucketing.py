"""
Task 4: FICO Score Bucketing

Create optimal buckets for FICO scores using MSE minimization or 
log-likelihood maximization with dynamic programming.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.optimize import minimize_scalar
import warnings
warnings.filterwarnings('ignore')

sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

# ============================================================================
# PART 1: DATA LOADING
# ============================================================================

def load_data(filepath='Task 3 and 4_Loan_Data.csv'):
    """Load the loan data"""
    try:
        df = pd.read_csv(filepath)
        print(f"Data loaded: {df.shape[0]} rows")
        return df
    except FileNotFoundError:
        # try alternative path
        try:
            df = pd.read_csv('../Task-3-credit-risk-analysis/Task 3 and 4_Loan_Data.csv')
            print(f"Data loaded from alternative path: {df.shape[0]} rows")
            return df
        except:
            print(f"File not found: {filepath}")
            return None

# ============================================================================
# PART 2: MSE-BASED BUCKETING
# ============================================================================

def calculate_mse(fico_scores, boundaries):
    """
    Calculate Mean Squared Error for given bucket boundaries.
    
    Parameters:
    -----------
    fico_scores : array
        Array of FICO scores
    boundaries : array
        Bucket boundaries (including min and max)
    
    Returns:
    --------
    float
        Total MSE
    """
    mse = 0
    sorted_scores = np.sort(fico_scores)
    
    for i in range(len(boundaries) - 1):
        # scores in this bucket
        mask = (sorted_scores >= boundaries[i]) & (sorted_scores < boundaries[i + 1])
        bucket_scores = sorted_scores[mask]
        
        if len(bucket_scores) > 0:
            # representative value (mean)
            representative = np.mean(bucket_scores)
            # squared error
            mse += np.sum((bucket_scores - representative) ** 2)
    
    return mse

def bucket_mse(fico_scores, n_buckets, min_score=300, max_score=850):
    """
    Find optimal bucket boundaries using MSE minimization.
    
    Uses quantile-based initialization and simple optimization.
    
    Parameters:
    -----------
    fico_scores : array
        FICO scores
    n_buckets : int
        Number of buckets
    min_score : float
        Minimum FICO score (default: 300)
    max_score : float
        Maximum FICO score (default: 850)
    
    Returns:
    --------
    array
        Optimal bucket boundaries
    """
    sorted_scores = np.sort(fico_scores)
    
    # initial boundaries using quantiles
    quantiles = np.linspace(0, 1, n_buckets + 1)
    boundaries = np.quantile(sorted_scores, quantiles)
    boundaries[0] = min_score
    boundaries[-1] = max_score
    
    # simple optimization: adjust boundaries to minimize MSE
    # for each interior boundary, try small adjustments
    best_mse = calculate_mse(sorted_scores, boundaries)
    improved = True
    iterations = 0
    max_iterations = 100
    
    while improved and iterations < max_iterations:
        improved = False
        iterations += 1
        
        # try adjusting each interior boundary
        for i in range(1, len(boundaries) - 1):
            current_boundary = boundaries[i]
            
            # try moving boundary slightly
            for adjustment in [-10, -5, -1, 1, 5, 10]:
                new_boundary = current_boundary + adjustment
                
                # check if valid
                if (boundaries[i-1] < new_boundary < boundaries[i+1]):
                    test_boundaries = boundaries.copy()
                    test_boundaries[i] = new_boundary
                    test_mse = calculate_mse(sorted_scores, test_boundaries)
                    
                    if test_mse < best_mse:
                        boundaries = test_boundaries
                        best_mse = test_mse
                        improved = True
                        break
            
            if improved:
                break
    
    return boundaries

# ============================================================================
# PART 3: LOG-LIKELIHOOD BUCKETING (DYNAMIC PROGRAMMING)
# ============================================================================

def calculate_loglikelihood(fico_scores, defaults, boundaries):
    """
    Calculate log-likelihood for given bucket boundaries.
    
    Parameters:
    -----------
    fico_scores : array
        FICO scores (sorted)
    defaults : array
        Default indicators (sorted same as fico_scores)
    boundaries : array
        Bucket boundaries
    
    Returns:
    --------
    float
        Log-likelihood value
    """
    loglikelihood = 0
    
    for i in range(len(boundaries) - 1):
        # find scores in this bucket
        mask = (fico_scores >= boundaries[i]) & (fico_scores < boundaries[i + 1])
        bucket_defaults = defaults[mask]
        
        ni = len(bucket_defaults)  # number of records
        ki = np.sum(bucket_defaults)  # number of defaults
        
        if ni > 0:
            pi = ki / ni  # probability of default
            
            # avoid log(0)
            if pi == 0:
                pi = 1e-10
            if pi == 1:
                pi = 1 - 1e-10
            
            # log-likelihood contribution
            loglikelihood += ki * np.log(pi) + (ni - ki) * np.log(1 - pi)
    
    return loglikelihood

def bucket_loglikelihood_dp(fico_scores, defaults, n_buckets, min_score=300, max_score=850):
    """
    Find optimal bucket boundaries using log-likelihood maximization with DP.
    
    Parameters:
    -----------
    fico_scores : array
        FICO scores
    defaults : array
        Default indicators
    n_buckets : int
        Number of buckets
    min_score : float
        Minimum FICO score
    max_score : float
        Maximum FICO score
    
    Returns:
    --------
    array
        Optimal bucket boundaries
    """
    # sort by FICO score
    sorted_indices = np.argsort(fico_scores)
    fico_sorted = fico_scores[sorted_indices]
    defaults_sorted = defaults[sorted_indices]
    
    n = len(fico_sorted)
    
    # memoization table: dp[k][i][j] = best log-likelihood for k buckets in range [i, j]
    # simplified: use dictionary for memoization
    memo = {}
    
    def dp_solve(start_idx, end_idx, k_buckets):
        """
        Solve subproblem: k buckets for scores from start_idx to end_idx.
        """
        if (start_idx, end_idx, k_buckets) in memo:
            return memo[(start_idx, end_idx, k_buckets)]
        
        # base case: 1 bucket
        if k_buckets == 1:
            boundaries = [fico_sorted[start_idx], fico_sorted[end_idx-1] + 1]
            score = calculate_loglikelihood(
                fico_sorted[start_idx:end_idx],
                defaults_sorted[start_idx:end_idx],
                boundaries
            )
            memo[(start_idx, end_idx, k_buckets)] = (score, boundaries)
            return score, boundaries
        
        # recursive case: try all possible splits
        best_score = -np.inf
        best_boundaries = None
        
        # try splitting at different points
        # need at least 1 score per bucket, so:
        min_left = k_buckets - 1  # minimum scores for right side
        max_left = end_idx - start_idx - (k_buckets - 1)  # maximum scores for left side
        
        for split_idx in range(start_idx + 1, end_idx - min_left + 1):
            # left side: k-1 buckets
            left_score, left_boundaries = dp_solve(start_idx, split_idx, k_buckets - 1)
            
            # right side: 1 bucket
            right_score, right_boundaries = dp_solve(split_idx, end_idx, 1)
            
            # combine
            total_score = left_score + right_score
            
            if total_score > best_score:
                best_score = total_score
                # combine boundaries (remove duplicate at split point)
                best_boundaries = left_boundaries[:-1] + right_boundaries
        
        memo[(start_idx, end_idx, k_buckets)] = (best_score, best_boundaries)
        return best_score, best_boundaries
    
    # solve for all n_buckets
    score, boundaries = dp_solve(0, n, n_buckets)
    
    # ensure boundaries include min and max
    boundaries[0] = min_score
    boundaries[-1] = max_score
    
    return np.array(boundaries)

def bucket_loglikelihood_simple(fico_scores, defaults, n_buckets, min_score=300, max_score=850):
    """
    Simplified log-likelihood bucketing using quantile-based approach with optimization.
    
    This is a faster alternative to full DP that still considers defaults.
    """
    sorted_indices = np.argsort(fico_scores)
    fico_sorted = fico_scores[sorted_indices]
    defaults_sorted = defaults[sorted_indices]
    
    # start with quantile-based boundaries
    quantiles = np.linspace(0, 1, n_buckets + 1)
    boundaries = np.quantile(fico_sorted, quantiles)
    boundaries[0] = min_score
    boundaries[-1] = max_score
    
    # optimize boundaries to maximize log-likelihood
    best_ll = calculate_loglikelihood(fico_sorted, defaults_sorted, boundaries)
    improved = True
    iterations = 0
    max_iterations = 50
    
    while improved and iterations < max_iterations:
        improved = False
        iterations += 1
        
        for i in range(1, len(boundaries) - 1):
            current = boundaries[i]
            
            # try adjustments
            for adj in [-20, -10, -5, 5, 10, 20]:
                new_boundary = current + adj
                
                if boundaries[i-1] < new_boundary < boundaries[i+1]:
                    test_boundaries = boundaries.copy()
                    test_boundaries[i] = new_boundary
                    test_ll = calculate_loglikelihood(fico_sorted, defaults_sorted, test_boundaries)
                    
                    if test_ll > best_ll:
                        boundaries = test_boundaries
                        best_ll = test_ll
                        improved = True
                        break
            
            if improved:
                break
    
    return boundaries

# ============================================================================
# PART 4: RATING MAP FUNCTIONS
# ============================================================================

def fico_to_rating(fico_score, boundaries):
    """
    Map FICO score to rating (lower rating = better credit).
    
    Parameters:
    -----------
    fico_score : float
        FICO score (300-850)
    boundaries : array
        Bucket boundaries
    
    Returns:
    --------
    int
        Rating (1 = best, higher = worse)
    """
    # find which bucket
    for i in range(len(boundaries) - 1):
        if boundaries[i] <= fico_score < boundaries[i + 1]:
            # lower FICO = higher rating (worse)
            # so we reverse: first bucket (best scores) = rating 1
            return len(boundaries) - 1 - i
    
    # handle edge cases
    if fico_score < boundaries[0]:
        return len(boundaries) - 1
    if fico_score >= boundaries[-1]:
        return 1
    
    return 1

def create_rating_map(boundaries):
    """
    Create and display rating map.
    
    Parameters:
    -----------
    boundaries : array
        Bucket boundaries
    
    Returns:
    --------
    function
        Rating mapping function
    """
    print("\n" + "=" * 70)
    print("FICO SCORE RATING MAP")
    print("=" * 70)
    print("(Lower rating = Better credit)")
    print("-" * 70)
    
    # display from best to worst (rating 1 to highest)
    n_buckets = len(boundaries) - 1
    for i in range(n_buckets):
        rating = i + 1
        # boundaries go from low to high, but rating 1 = best (high FICO)
        lower_idx = n_buckets - 1 - i
        upper_idx = n_buckets - i
        
        lower = boundaries[lower_idx]
        upper = boundaries[upper_idx] if upper_idx < len(boundaries) else boundaries[-1]
        
        print(f"Rating {rating}: FICO {lower:.0f} - {upper:.0f}")
    
    print("=" * 70)
    
    return lambda score: fico_to_rating(score, boundaries)

# ============================================================================
# PART 5: EVALUATION AND VISUALIZATION
# ============================================================================

def evaluate_buckets(fico_scores, defaults, boundaries):
    """
    Evaluate bucket quality by calculating PD for each bucket.
    
    Parameters:
    -----------
    fico_scores : array
        FICO scores
    defaults : array
        Default indicators
    boundaries : array
        Bucket boundaries
    
    Returns:
    --------
    dict
        Rating -> PD mapping
    """
    ratings = [fico_to_rating(score, boundaries) for score in fico_scores]
    ratings = np.array(ratings)
    
    bucket_stats = {}
    for rating in sorted(set(ratings)):
        mask = ratings == rating
        n = np.sum(mask)
        k = np.sum(defaults[mask])
        pd = k / n if n > 0 else 0
        
        bucket_stats[rating] = {
            'count': n,
            'defaults': k,
            'pd': pd,
            'avg_fico': np.mean(fico_scores[mask]) if n > 0 else 0
        }
    
    return bucket_stats

def plot_buckets(fico_scores, defaults, boundaries, method_name):
    """
    Create visualizations of bucket boundaries and PD by rating.
    """
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # plot 1: FICO score distribution with boundaries
    ax1 = axes[0, 0]
    ax1.hist(fico_scores, bins=50, alpha=0.7, edgecolor='black')
    for boundary in boundaries:
        ax1.axvline(boundary, color='red', linestyle='--', linewidth=2)
    ax1.set_xlabel('FICO Score')
    ax1.set_ylabel('Frequency')
    ax1.set_title(f'FICO Score Distribution with Bucket Boundaries\n({method_name})')
    ax1.grid(True, alpha=0.3)
    
    # plot 2: PD by rating
    ax2 = axes[0, 1]
    bucket_stats = evaluate_buckets(fico_scores, defaults, boundaries)
    ratings = sorted(bucket_stats.keys())
    pds = [bucket_stats[r]['pd'] for r in ratings]
    ax2.bar(ratings, pds, alpha=0.7, edgecolor='black')
    ax2.set_xlabel('Rating (Lower = Better Credit)')
    ax2.set_ylabel('Probability of Default')
    ax2.set_title('PD by Rating')
    ax2.grid(True, alpha=0.3, axis='y')
    
    # plot 3: Average FICO by rating
    ax3 = axes[1, 0]
    avg_ficos = [bucket_stats[r]['avg_fico'] for r in ratings]
    ax3.bar(ratings, avg_ficos, alpha=0.7, edgecolor='black', color='green')
    ax3.set_xlabel('Rating')
    ax3.set_ylabel('Average FICO Score')
    ax3.set_title('Average FICO Score by Rating')
    ax3.grid(True, alpha=0.3, axis='y')
    
    # plot 4: Count of borrowers by rating
    ax4 = axes[1, 1]
    counts = [bucket_stats[r]['count'] for r in ratings]
    ax4.bar(ratings, counts, alpha=0.7, edgecolor='black', color='orange')
    ax4.set_xlabel('Rating')
    ax4.set_ylabel('Number of Borrowers')
    ax4.set_title('Borrower Count by Rating')
    ax4.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    filename = f'fico_bucketing_{method_name.lower().replace(" ", "_")}.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"\nVisualizations saved to '{filename}'")
    plt.show()

# ============================================================================
# PART 6: MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("FICO SCORE BUCKETING")
    print("=" * 70)
    
    # load data
    df = load_data()
    if df is None:
        print("\nCannot proceed without data file.")
        exit()
    
    # extract FICO scores and defaults
    fico_scores = df['fico_score'].values
    defaults = df['default'].values
    
    print(f"\nFICO score range: {fico_scores.min()} - {fico_scores.max()}")
    print(f"Total borrowers: {len(fico_scores)}")
    print(f"Default rate: {defaults.mean():.2%}")
    
    # number of buckets (can be adjusted)
    n_buckets = 5
    print(f"\nNumber of buckets: {n_buckets}")
    
    # ========================================================================
    # METHOD 1: MSE-Based Bucketing
    # ========================================================================
    print("\n" + "=" * 70)
    print("METHOD 1: MSE-BASED BUCKETING")
    print("=" * 70)
    
    boundaries_mse = bucket_mse(fico_scores, n_buckets)
    print(f"\nBoundaries: {boundaries_mse}")
    
    mse_value = calculate_mse(fico_scores, boundaries_mse)
    print(f"MSE: {mse_value:.2f}")
    
    # create rating map
    rating_map_mse = create_rating_map(boundaries_mse)
    
    # evaluate
    bucket_stats_mse = evaluate_buckets(fico_scores, defaults, boundaries_mse)
    print("\nBucket Statistics:")
    print("-" * 70)
    for rating in sorted(bucket_stats_mse.keys()):
        stats = bucket_stats_mse[rating]
        print(f"Rating {rating}: {stats['count']} borrowers, "
              f"{stats['defaults']} defaults, PD = {stats['pd']:.2%}, "
              f"Avg FICO = {stats['avg_fico']:.0f}")
    
    # visualize
    plot_buckets(fico_scores, defaults, boundaries_mse, "MSE Method")
    
    # ========================================================================
    # METHOD 2: Log-Likelihood Bucketing
    # ========================================================================
    print("\n" + "=" * 70)
    print("METHOD 2: LOG-LIKELIHOOD BUCKETING")
    print("=" * 70)
    
    # use simplified version (faster than full DP)
    print("\nUsing simplified log-likelihood optimization...")
    boundaries_ll = bucket_loglikelihood_simple(fico_scores, defaults, n_buckets)
    print(f"\nBoundaries: {boundaries_ll}")
    
    sorted_indices = np.argsort(fico_scores)
    fico_sorted = fico_scores[sorted_indices]
    defaults_sorted = defaults[sorted_indices]
    ll_value = calculate_loglikelihood(fico_sorted, defaults_sorted, boundaries_ll)
    print(f"Log-Likelihood: {ll_value:.2f}")
    
    # create rating map
    rating_map_ll = create_rating_map(boundaries_ll)
    
    # evaluate
    bucket_stats_ll = evaluate_buckets(fico_scores, defaults, boundaries_ll)
    print("\nBucket Statistics:")
    print("-" * 70)
    for rating in sorted(bucket_stats_ll.keys()):
        stats = bucket_stats_ll[rating]
        print(f"Rating {rating}: {stats['count']} borrowers, "
              f"{stats['defaults']} defaults, PD = {stats['pd']:.2%}, "
              f"Avg FICO = {stats['avg_fico']:.0f}")
    
    # visualize
    plot_buckets(fico_scores, defaults, boundaries_ll, "Log-Likelihood Method")
    
    # ========================================================================
    # COMPARISON
    # ========================================================================
    print("\n" + "=" * 70)
    print("COMPARISON")
    print("=" * 70)
    
    print("\nMSE Method:")
    print(f"  Boundaries: {boundaries_mse}")
    print(f"  MSE: {mse_value:.2f}")
    
    print("\nLog-Likelihood Method:")
    print(f"  Boundaries: {boundaries_ll}")
    print(f"  Log-Likelihood: {ll_value:.2f}")
    
    print("\n" + "=" * 70)
    print("ANALYSIS COMPLETE")
    print("=" * 70)
    print("\nYou can now use the rating_map functions to convert FICO scores to ratings.")
    print("=" * 70)

