"""
Phase 1.1: Data Loading and Exploration

Loading natural gas price data and doing some basic analysis
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# make plots look nicer
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

print("=" * 70)
print("PHASE 1.1: DATA LOADING AND EXPLORATION")
print("=" * 70)

# load the data
print("\nLoading data...")
df = pd.read_csv('Nat_Gas.csv')

print(f"Data loaded: {df.shape[0]} rows, {df.shape[1]} columns")
print(f"Columns: {list(df.columns)}")

print("\n" + "-" * 70)
print("Examining raw data...")
print("-" * 70)

# quick look at the data
print("\nFirst few rows:")
print(df.head(10))

print("\nLast few rows:")
print(df.tail())

# check what types we have
print("\nData types:")
print(df.dtypes)

# check for missing data
print("\nMissing values:")
print(df.isnull().sum())

print("\n" + "-" * 70)
print("Cleaning data...")
print("-" * 70)

# convert dates - they're strings right now, need to be datetime
print("\nConverting dates...")
df['Dates'] = pd.to_datetime(df['Dates'], format='%m/%d/%y')
print(f"Done. Example date: {df['Dates'].iloc[0]}")

# prices are in scientific notation, convert to regular numbers
print("\nConverting prices...")
df['Prices'] = df['Prices'].astype(float)
print(f"Done. Example price: ${df['Prices'].iloc[0]:.2f}")

# sort by date to make sure everything is in order
print("\nSorting by date...")
df = df.sort_values('Dates').reset_index(drop=True)
print(f"Date range: {df['Dates'].min().strftime('%Y-%m-%d')} to {df['Dates'].max().strftime('%Y-%m-%d')}")

# extract some useful date features for later
print("\nExtracting date features...")
df['Year'] = df['Dates'].dt.year
df['Month'] = df['Dates'].dt.month
df['MonthName'] = df['Dates'].dt.strftime('%B')
df['Quarter'] = df['Dates'].dt.quarter
print(f"Added: Year, Month, MonthName, Quarter")

print("\n" + "-" * 70)
print("Exploring data...")
print("-" * 70)

# basic info
print(f"\nTotal data points: {len(df)}")
print(f"Date range: {df['Dates'].min().strftime('%B %d, %Y')} to {df['Dates'].max().strftime('%B %d, %Y')}")
print(f"Time span: {(df['Dates'].max() - df['Dates'].min()).days} days ({len(df)} months)")

# price stats
print("\nPrice statistics:")
print(df['Prices'].describe())

# some additional stats
print(f"\nMean: ${df['Prices'].mean():.2f}")
print(f"Median: ${df['Prices'].median():.2f}")
print(f"Std dev: ${df['Prices'].std():.2f}")
min_idx = df['Prices'].idxmin()
max_idx = df['Prices'].idxmax()
print(f"Min: ${df['Prices'].min():.2f} on {df.loc[min_idx, 'Dates'].strftime('%Y-%m-%d')}")
print(f"Max: ${df['Prices'].max():.2f} on {df.loc[max_idx, 'Dates'].strftime('%Y-%m-%d')}")
print(f"Range: ${df['Prices'].max() - df['Prices'].min():.2f}")

# data quality checks
print(f"\nData quality:")
print(f"Missing values: {df.isnull().sum().sum()}")
print(f"Duplicate dates: {df['Dates'].duplicated().sum()}")
print(f"Negative prices: {(df['Prices'] < 0).sum()}")

# yearly breakdown
print("\nYearly summary:")
yearly_stats = df.groupby('Year')['Prices'].agg(['mean', 'min', 'max', 'std'])
print(yearly_stats.round(2))

print("\n" + "-" * 70)
print("Creating visualizations...")
print("-" * 70)

# create plots
fig = plt.figure(figsize=(15, 10))

# plot 1: price over time
print("\nPlot 1: Price over time...")
ax1 = plt.subplot(2, 2, 1)
plt.plot(df['Dates'], df['Prices'], marker='o', markersize=4, linewidth=1.5, 
         color='#2E86AB', label='Natural Gas Price')
plt.title('Natural Gas Price Over Time\n(Monthly Data)', fontsize=14, fontweight='bold')
plt.xlabel('Date', fontsize=12)
plt.ylabel('Price ($)', fontsize=12)
plt.grid(True, alpha=0.3)
plt.legend()
plt.xticks(rotation=45)

# plot 2: price distribution
print("Plot 2: Price distribution...")
ax2 = plt.subplot(2, 2, 2)
plt.hist(df['Prices'], bins=15, color='#A23B72', edgecolor='black', alpha=0.7)
plt.title('Distribution of Natural Gas Prices', fontsize=14, fontweight='bold')
plt.xlabel('Price ($)', fontsize=12)
plt.ylabel('Frequency (Number of Months)', fontsize=12)
plt.grid(True, alpha=0.3, axis='y')

# add mean and median lines
mean_price = df['Prices'].mean()
median_price = df['Prices'].median()
plt.axvline(mean_price, color='red', linestyle='--', linewidth=2, label=f'Mean: ${mean_price:.2f}')
plt.axvline(median_price, color='green', linestyle='--', linewidth=2, label=f'Median: ${median_price:.2f}')
plt.legend()

# plot 3: seasonal pattern by month
print("Plot 3: Price by month (seasonal pattern)...")
ax3 = plt.subplot(2, 2, 3)

month_order = ['January', 'February', 'March', 'April', 'May', 'June',
               'July', 'August', 'September', 'October', 'November', 'December']
df_sorted = df.copy()
df_sorted['MonthName'] = pd.Categorical(df_sorted['MonthName'], categories=month_order, ordered=True)
df_sorted = df_sorted.sort_values('MonthName')

# boxplot to show distribution by month
box_plot = plt.boxplot([df_sorted[df_sorted['MonthName'] == month]['Prices'].values 
                        for month in month_order],
                       labels=[m[:3] for m in month_order],
                       patch_artist=True)

for patch in box_plot['boxes']:
    patch.set_facecolor('#F18F01')
    patch.set_alpha(0.7)

plt.title('Natural Gas Price by Month\n(Seasonal Pattern Analysis)', fontsize=14, fontweight='bold')
plt.xlabel('Month', fontsize=12)
plt.ylabel('Price ($)', fontsize=12)
plt.grid(True, alpha=0.3, axis='y')
plt.xticks(rotation=45)

# plot 4: compare years
print("Plot 4: Yearly comparison...")
ax4 = plt.subplot(2, 2, 4)

years = df['Year'].unique()
colors = plt.cm.Set3(np.linspace(0, 1, len(years)))

for year, color in zip(years, colors):
    year_data = df[df['Year'] == year]
    plt.plot(year_data['Month'], year_data['Prices'], 
             marker='o', label=str(year), linewidth=2, color=color)

plt.title('Natural Gas Price: Yearly Comparison', fontsize=14, fontweight='bold')
plt.xlabel('Month', fontsize=12)
plt.ylabel('Price ($)', fontsize=12)
plt.xticks(range(1, 13), ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                          'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])
plt.legend(title='Year', fontsize=9)
plt.grid(True, alpha=0.3)

# save and show
plt.tight_layout()
plt.savefig('phase_1_1_visualizations.png', dpi=300, bbox_inches='tight')
print("\nVisualizations saved to 'phase_1_1_visualizations.png'")
plt.show()

print("\n" + "-" * 70)
print("Cleaned data sample:")
print("-" * 70)

print("\nFirst 10 rows:")
print(df[['Dates', 'Prices', 'Year', 'Month', 'MonthName']].head(10).to_string(index=False))

print("\nLast 10 rows:")
print(df[['Dates', 'Prices', 'Year', 'Month', 'MonthName']].tail(10).to_string(index=False))

print("\n" + "=" * 70)
print("SUMMARY")
print("=" * 70)

print(f"\nDataset: {len(df)} monthly price points")
print(f"Price range: ${df['Prices'].min():.2f} - ${df['Prices'].max():.2f}")
print(f"Average: ${df['Prices'].mean():.2f}")
print(f"Period: {df['Dates'].min().strftime('%B %Y')} to {df['Dates'].max().strftime('%B %Y')}")

print("\n" + "=" * 70)

