# Task 1: Natural Gas Price Analysis - Complete Learning Guide

## Table of Contents
1. [Introduction to Quantitative Trading](#introduction-to-quantitative-trading)
2. [Understanding Commodity Storage Contracts](#understanding-commodity-storage-contracts)
3. [The Problem Statement](#the-problem-statement)
4. [Understanding the Data](#understanding-the-data)
5. [Key Concepts You Need to Know](#key-concepts-you-need-to-know)
6. [Step-by-Step Approach](#step-by-step-approach)
7. [Technical Implementation Guide](#technical-implementation-guide)
8. [What to Look For in Your Analysis](#what-to-look-for-in-your-analysis)
9. [Resources and Next Steps](#resources-and-next-steps)

---

## Introduction to Quantitative Trading

### What is Quantitative Trading?

**Quantitative trading** (also called "quant trading" or "algorithmic trading") is a method of trading that uses mathematical models, statistical analysis, and computer algorithms to make trading decisions. Instead of relying on human intuition or gut feelings, quantitative traders:

- Analyze large amounts of historical data
- Identify patterns and relationships
- Build mathematical models to predict future prices
- Automate trading decisions based on these models

### Why is This Important?

In modern finance, especially at firms like JPMorgan Chase, quantitative researchers help:
- **Price financial instruments accurately**: Determine what something is worth
- **Manage risk**: Understand potential losses
- **Identify trading opportunities**: Find profitable strategies
- **Make data-driven decisions**: Reduce emotional bias in trading

### The Role of a Quantitative Researcher

As a quantitative researcher, you would:
1. **Collect and clean data** from various sources
2. **Analyze patterns** in historical data
3. **Build predictive models** using statistics and machine learning
4. **Backtest strategies** to see if they would have worked historically
5. **Implement solutions** that traders can use in real-time

---

## Understanding Commodity Storage Contracts

### What is a Commodity?

A **commodity** is a basic good that is interchangeable with other goods of the same type. Examples include:
- **Energy**: Natural gas, crude oil, electricity
- **Metals**: Gold, silver, copper
- **Agriculture**: Wheat, corn, coffee

### What is a Storage Contract?

A **commodity storage contract** is an agreement between:
- **Storage owner** (warehouse/underground facility)
- **Client** (producer, refiner, trader, distributor, hedge fund, etc.)

The contract specifies:
- **Quantity**: How much commodity will be stored
- **Duration**: How long it will be stored
- **Fees**: Periodic charges for storage
- **Limits**: Restrictions on when/how much can be added (injection) or removed (withdrawal)

### Key Terms Explained

1. **Injection Date**: When the commodity is **purchased and stored**
   - Example: Buying natural gas in summer when prices are lower

2. **Withdrawal Date**: When the commodity is **removed from storage and sold**
   - Example: Selling natural gas in winter when prices are higher

3. **Seasonal Price Differential**: The difference in price between seasons
   - Natural gas is typically cheaper in summer (low demand) and more expensive in winter (high demand for heating)

### Why Do People Use Storage Contracts?

**Example Strategy:**
- A trading firm buys natural gas in **July** (summer) at $2.50 per unit
- Stores it in an underground facility
- Sells it in **January** (winter) at $4.00 per unit
- **Profit** = $4.00 - $2.50 - storage costs

This is called **arbitrage** - taking advantage of price differences across time.

### Who Uses These Contracts?

1. **Producers**: Need to store excess production
2. **Refiners**: Store raw materials for processing
3. **Transporters**: Store commodities during transit
4. **Distributors**: Maintain inventory for customers
5. **Trading Firms/Hedge Funds**: Profit from seasonal price differences

---

## The Problem Statement

### The Scenario

You are a quantitative researcher at JPMorgan Chase. Alex (a VP on the trading desk) wants to start trading natural gas storage contracts, but there's a problem:

**The Problem**: The available market data is not granular enough to price contracts accurately.

### What Does "Not Granular Enough" Mean?

Currently, the data only has:
- **Monthly snapshots**: One price point per month (at the end of each month)
- **Limited future data**: Only about 18 months ahead

But to price storage contracts, you need:
- **Daily prices**: What is the price on any specific date?
- **Longer-term forecasts**: Prices for contracts that might last 2+ years

### Your Mission

1. **Interpolate** historical data: Estimate prices for dates between monthly snapshots
2. **Extrapolate** future data: Predict prices for dates beyond the available data (up to 1 year ahead)
3. **Consider seasonality**: Account for how prices change with seasons/months
4. **Build a function**: Create code that takes any date (past or future) and returns a price estimate

### Why This Matters

If a client wants to:
- Store gas from **March 15, 2024** to **December 10, 2024**
- You need to know the price on both dates to calculate profitability
- Monthly snapshots alone aren't enough - you need daily granularity

---

## Understanding the Data

### Data Format

The data is in a CSV file (`Nat_Gas.csv`) with two columns:

| Column | Description | Example |
|--------|-------------|---------|
| **Dates** | End-of-month dates | 10/31/20, 11/30/20, etc. |
| **Prices** | Natural gas price (in scientific notation) | 1.01E+01 = $10.10 |

### Data Range

- **Start Date**: October 31, 2020
- **End Date**: September 30, 2024
- **Frequency**: Monthly (one price per month)
- **Total Data Points**: ~48 months of data

### Understanding Scientific Notation

The prices are in scientific notation:
- `1.01E+01` = 1.01 × 10¹ = **10.10**
- `1.03E+01` = 1.03 × 10¹ = **10.30**
- `9.84E+00` = 9.84 × 10⁰ = **9.84**

**Note**: You'll need to convert these to regular decimal numbers in your code.

### Data Characteristics

Looking at the data, you can observe:
- Prices range roughly from **$9.84 to $12.80**
- There appear to be **seasonal patterns** (prices often higher in winter months)
- There's a general **upward trend** over the 4-year period
- Some **volatility** (prices fluctuate month-to-month)

---

## Key Concepts You Need to Know

### 1. Time Series Data

**Definition**: Data points collected at regular time intervals (daily, monthly, yearly)

**In This Task**: Monthly natural gas prices from Oct 2020 to Sep 2024

**Why It Matters**: You need to understand how prices change over time to make predictions.

### 2. Interpolation

**Definition**: Estimating values **between** known data points

**Example**: 
- You know price on Oct 31 = $10.10
- You know price on Nov 30 = $10.30
- **Interpolation**: Estimate price on Nov 15 ≈ $10.20

**Methods**:
- **Linear interpolation**: Draw a straight line between points
- **Polynomial interpolation**: Use curves to fit data
- **Spline interpolation**: Use smooth curves that pass through all points

### 3. Extrapolation

**Definition**: Estimating values **beyond** known data points (predicting the future)

**Example**:
- You have data until Sep 2024
- **Extrapolation**: Predict price in Dec 2024, Jan 2025, etc.

**Methods**:
- **Trend extrapolation**: Continue the overall trend
- **Seasonal models**: Use historical seasonal patterns
- **Time series forecasting**: ARIMA, exponential smoothing, etc.

### 4. Seasonality

**Definition**: Regular, predictable patterns that repeat over time (daily, weekly, monthly, yearly)

**Natural Gas Seasonality**:
- **Winter** (Dec-Feb): Higher demand (heating) → **Higher prices**
- **Summer** (Jun-Aug): Lower demand → **Lower prices**
- **Spring/Fall**: Transition periods

**Why It Matters**: You must account for seasonality when predicting future prices.

### 5. Trend Analysis

**Definition**: The general direction of prices over time (upward, downward, or sideways)

**In This Data**: Prices generally increased from ~$10 in 2020 to ~$12+ in 2024

**Why It Matters**: Helps distinguish between:
- **Long-term trend**: Overall price direction
- **Seasonal fluctuations**: Short-term cyclical patterns

### 6. Data Visualization

**Why Visualize?**
- **Identify patterns**: See trends and seasonality visually
- **Spot anomalies**: Find unusual data points
- **Validate models**: Check if your predictions make sense

**Common Visualizations**:
- **Line plots**: Show price over time
- **Seasonal plots**: Compare same months across years
- **Box plots**: Show price distribution by month
- **Heatmaps**: Show price patterns by month/year

---

## Step-by-Step Approach

### Phase 1: Data Loading and Exploration

#### Step 1.1: Load the Data
```python
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Load CSV file
df = pd.read_csv('Nat_Gas.csv')

# Convert dates to datetime format
df['Dates'] = pd.to_datetime(df['Dates'])

# Convert prices from scientific notation to float
df['Prices'] = df['Prices'].astype(float)
```

#### Step 1.2: Explore the Data
- Check data shape, missing values, data types
- Calculate basic statistics (mean, median, min, max, standard deviation)
- Understand the date range

#### Step 1.3: Initial Visualization
- Plot price over time
- Look for trends and patterns

### Phase 2: Data Analysis

#### Step 2.1: Identify Seasonal Patterns
- Extract month from dates
- Calculate average price by month
- Visualize seasonal patterns (box plots, line plots by month)

#### Step 2.2: Identify Trends
- Calculate moving averages
- Fit trend lines (linear, polynomial)
- Determine if trend is upward, downward, or stable

#### Step 2.3: Analyze Volatility
- Calculate month-to-month changes
- Identify periods of high/low volatility
- Understand price stability

### Phase 3: Model Building

#### Step 3.1: Choose Your Approach

**Option A: Simple Interpolation + Seasonal Extrapolation**
- Use interpolation for dates between monthly snapshots
- Use historical seasonal patterns for future predictions

**Option B: Time Series Models**
- ARIMA (AutoRegressive Integrated Moving Average)
- Exponential Smoothing
- Prophet (Facebook's time series forecasting tool)

**Option C: Machine Learning**
- Linear regression with time features
- Random Forest / XGBoost
- Neural networks (LSTM for time series)

#### Step 3.2: Build the Model
- Split data: Use historical data to train, recent data to validate
- Fit the model
- Evaluate performance

### Phase 4: Implementation

#### Step 4.1: Create Price Estimation Function
```python
def estimate_price(date):
    """
    Takes a date as input and returns estimated natural gas price.
    
    Parameters:
    date: datetime object or string (e.g., '2024-03-15')
    
    Returns:
    float: Estimated price
    """
    # Your implementation here
    pass
```

#### Step 4.2: Handle Different Scenarios
- **Historical dates** (within data range): Use interpolation
- **Future dates** (beyond data): Use extrapolation
- **Exact monthly dates**: Return actual data if available

### Phase 5: Validation and Visualization

#### Step 5.1: Validate Your Model
- Compare predictions to actual values (for historical data)
- Check if predictions make sense (e.g., winter prices higher than summer)
- Visualize predictions vs. actuals

#### Step 5.2: Create Comprehensive Visualizations
- Historical data with interpolated values
- Future predictions with confidence intervals
- Seasonal patterns
- Trend analysis

---

## Technical Implementation Guide

### Essential Python Libraries

```python
import pandas as pd          # Data manipulation
import numpy as np           # Numerical operations
import matplotlib.pyplot as plt  # Basic plotting
import seaborn as sns        # Advanced plotting
from datetime import datetime, timedelta
from scipy import interpolate    # Interpolation functions
from sklearn.linear_model import LinearRegression  # ML models
from statsmodels.tsa.seasonal import seasonal_decompose  # Time series
```

### Key Functions You'll Need

#### 1. Data Loading and Cleaning
```python
def load_and_clean_data(filepath):
    df = pd.read_csv(filepath)
    df['Dates'] = pd.to_datetime(df['Dates'])
    df['Prices'] = df['Prices'].astype(float)
    df = df.sort_values('Dates').reset_index(drop=True)
    return df
```

#### 2. Extract Time Features
```python
def extract_features(df):
    df['Year'] = df['Dates'].dt.year
    df['Month'] = df['Dates'].dt.month
    df['Day'] = df['Dates'].dt.day
    df['DayOfYear'] = df['Dates'].dt.dayofyear
    return df
```

#### 3. Interpolation Function
```python
def interpolate_price(df, target_date):
    # Convert dates to numeric (days since first date)
    first_date = df['Dates'].min()
    df['Days'] = (df['Dates'] - first_date).dt.days
    target_days = (target_date - first_date).days
    
    # Use scipy interpolation
    f = interpolate.interp1d(df['Days'], df['Prices'], 
                            kind='linear', fill_value='extrapolate')
    return float(f(target_days))
```

#### 4. Seasonal Analysis
```python
def get_seasonal_pattern(df):
    # Calculate average price by month
    monthly_avg = df.groupby('Month')['Prices'].mean()
    return monthly_avg
```

#### 5. Future Price Prediction
```python
def predict_future_price(df, target_date):
    # Extract seasonal component
    seasonal_pattern = get_seasonal_pattern(df)
    target_month = target_date.month
    
    # Get base seasonal price
    base_price = seasonal_pattern[target_month]
    
    # Adjust for trend (simplified example)
    # You would implement more sophisticated trend analysis here
    trend_factor = calculate_trend(df)
    
    predicted_price = base_price * trend_factor
    return predicted_price
```

### Complete Function Template

```python
def estimate_price(date):
    """
    Main function to estimate natural gas price for any date.
    
    Args:
        date: datetime object or string in format 'YYYY-MM-DD'
    
    Returns:
        float: Estimated price
    """
    # Load data
    df = load_and_clean_data('Nat_Gas.csv')
    
    # Convert input date
    if isinstance(date, str):
        date = pd.to_datetime(date)
    
    # Check if date is in historical range
    min_date = df['Dates'].min()
    max_date = df['Dates'].max()
    
    if date <= max_date:
        # Use interpolation for historical dates
        return interpolate_price(df, date)
    else:
        # Use extrapolation for future dates
        return predict_future_price(df, date)
```

---

## What to Look For in Your Analysis

### 1. Seasonal Patterns

**Questions to Answer**:
- Which months have the highest prices? (Likely winter: Dec, Jan, Feb)
- Which months have the lowest prices? (Likely summer: Jun, Jul, Aug)
- How consistent is the seasonal pattern across years?

**Visualization Ideas**:
- Box plot showing price distribution by month
- Line plot comparing same months across different years
- Heatmap showing price by month and year

### 2. Long-Term Trends

**Questions to Answer**:
- Is there an overall upward or downward trend?
- Is the trend linear or non-linear?
- Are there any structural breaks (sudden changes)?

**Visualization Ideas**:
- Price over time with trend line
- Moving averages (30-day, 90-day)
- Year-over-year comparison

### 3. Volatility Patterns

**Questions to Answer**:
- Which periods had the most price volatility?
- Is volatility consistent or does it change over time?
- Are there any extreme price movements (outliers)?

**Visualization Ideas**:
- Plot of month-to-month price changes
- Volatility by month
- Identify and mark outliers

### 4. Model Validation

**Questions to Answer**:
- How accurate are your predictions?
- Do predictions respect seasonal patterns?
- Are future predictions reasonable?

**Validation Methods**:
- **Hold-out validation**: Use last 6-12 months as test set
- **Cross-validation**: Train on different time periods
- **Visual inspection**: Plot predictions vs. actuals

---

## Resources and Next Steps

### Recommended Learning Resources

1. **Pandas Documentation**: https://pandas.pydata.org/docs/
   - Essential for data manipulation

2. **Matplotlib/Seaborn**: https://matplotlib.org/, https://seaborn.pydata.org/
   - For data visualization

3. **Time Series Analysis**:
   - "Introduction to Time Series Forecasting with Python" (online courses)
   - Statsmodels documentation: https://www.statsmodels.org/

4. **Commodity Markets**:
   - CME Group Education: https://www.cmegroup.com/education/
   - Understanding commodity storage: https://www.cmegroup.com/education/courses/introduction-to-energy/introduction-to-crude-oil/understanding-commodity-storage.html

### Next Steps for Your Learning

1. **Start Simple**: Begin with basic interpolation and visualization
2. **Experiment**: Try different methods and compare results
3. **Learn from Data**: Let the data guide you - what patterns do you see?
4. **Iterate**: Refine your model based on what you learn
5. **Document**: Keep notes on what works and what doesn't

### Key Takeaways

- **This is a learning exercise**: Focus on understanding concepts, not just completing the task
- **There's no single "right" answer**: Different approaches can work
- **Visualization is crucial**: You'll learn more from plots than numbers alone
- **Start simple, then improve**: Begin with basic methods, then add complexity
- **Understand the business context**: Why does this matter? How will it be used?

### Questions to Guide Your Learning

1. Why do natural gas prices have seasonal patterns?
2. What factors beyond seasonality might affect prices?
3. How would you validate that your model is accurate?
4. What are the limitations of your approach?
5. How would you explain your model to a trader who needs to use it?

---

## Conclusion

This task introduces you to fundamental concepts in quantitative finance:
- Working with time series data
- Understanding seasonality and trends
- Building predictive models
- Creating practical tools for traders

Remember: The goal is to **learn**, not just to complete. Take time to understand each concept, experiment with different approaches, and most importantly, **let the data tell its story**.

Good luck with your analysis! 🚀

