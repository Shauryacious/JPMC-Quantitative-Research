"""
Task 2: Natural Gas Storage Contract Pricing

Pricing model for storage contracts - calculates contract value based on
all cash flows (purchase, sale, storage, fees, transport)
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

# Price estimation functions (from task 1)

def load_price_data(filepath='../Task-1-Investigate-and-analyze-price-data/Nat_Gas.csv'):
    """Load the price data CSV"""
    # try task 1 dir first, fallback to current dir
    if not os.path.exists(filepath):
        filepath = 'Nat_Gas.csv'
    
    df = pd.read_csv(filepath)
    df['Dates'] = pd.to_datetime(df['Dates'])
    df['Prices'] = df['Prices'].astype(float)
    df = df.sort_values('Dates').reset_index(drop=True)
    df['Month'] = df['Dates'].dt.month  # for seasonal stuff
    
    return df

# cache the data so we don't reload every time
_price_data = None

def estimate_price(date, price_data=None):
    """
    Get price estimate for a given date.
    Uses interpolation for historical dates, seasonal+trend for future dates.
    """
    global _price_data
    
    # load data if needed
    if price_data is None:
        if _price_data is None:
            _price_data = load_price_data()
        price_data = _price_data
    
    # convert string to datetime if needed
    if isinstance(date, str):
        date = pd.to_datetime(date)
    
    min_date = price_data['Dates'].min()
    max_date = price_data['Dates'].max()
    
    # if date is in our data range, interpolate
    if min_date <= date <= max_date:
        before = price_data[price_data['Dates'] <= date].iloc[-1]
        after = price_data[price_data['Dates'] > date]
        
        if len(after) > 0:
            after = after.iloc[0]
            days_between = (after['Dates'] - before['Dates']).days
            days_to_date = (date - before['Dates']).days
            
            if days_between > 0:
                # linear interpolation
                price = before['Prices'] + (after['Prices'] - before['Prices']) * (days_to_date / days_between)
            else:
                price = before['Prices']
        else:
            price = before['Prices']  # at the end of data
    
    # for future dates, use seasonal pattern + trend
    else:
        # get average price by month (seasonal pattern)
        seasonal_pattern = price_data.groupby('Month')['Prices'].mean()
        target_month = date.month
        seasonal_price = seasonal_pattern[target_month]
        
        # calculate linear trend
        price_data['Days'] = (price_data['Dates'] - min_date).dt.days
        trend_coef = np.polyfit(price_data['Days'], price_data['Prices'], 1)
        
        # extrapolate trend
        future_days = (date - max_date).days
        trend_price = price_data['Prices'].iloc[-1] + trend_coef[0] * future_days
        
        # combine seasonal and trend (weighted)
        if future_days <= 365:
            price = 0.7 * seasonal_price + 0.3 * trend_price  # more seasonal for near-term
        else:
            price = 0.3 * seasonal_price + 0.7 * trend_price  # more trend for long-term
    
    return float(price)

# Main pricing function

def price_storage_contract(
    injection_dates,
    withdrawal_dates,
    injection_quantities,
    withdrawal_quantities,
    injection_rate,
    withdrawal_rate,
    max_storage,
    storage_cost,
    injection_fee=0,
    withdrawal_fee=0,
    transport_to=0,
    transport_from=0,
    price_function=None
):
    """
    Calculate the value of a natural gas storage contract.
    
    This function considers all cash flows:
    - Revenue from selling gas (withdrawal)
    - Costs from buying gas (injection)
    - Storage costs over time
    - Injection/withdrawal fees
    - Transportation costs
    
    Parameters:
    -----------
    injection_dates : list
        List of dates (strings or datetime) when gas is injected into storage
        Example: ['2024-07-15', '2024-08-01']
    
    withdrawal_dates : list
        List of dates (strings or datetime) when gas is withdrawn from storage
        Example: ['2024-12-15', '2025-01-10']
    
    injection_quantities : list
        List of quantities (MMBtu) to inject on each injection date
        Must match length of injection_dates
        Example: [1000000, 500000]  # 1M MMBtu, then 500K MMBtu
    
    withdrawal_quantities : list
        List of quantities (MMBtu) to withdraw on each withdrawal date
        Must match length of withdrawal_dates
        Example: [750000, 750000]  # 750K MMBtu each time
    
    injection_rate : float
        Maximum injection rate in MMBtu per day
        Example: 50000  # Can inject 50,000 MMBtu per day
    
    withdrawal_rate : float
        Maximum withdrawal rate in MMBtu per day
        Example: 50000  # Can withdraw 50,000 MMBtu per day
    
    max_storage : float
        Maximum storage capacity in MMBtu
        Example: 2000000  # Can store up to 2 million MMBtu
    
    storage_cost : dict
        Storage cost structure. Options:
        - {'type': 'monthly', 'rate': 100000}  # $100K per month
        - {'type': 'per_unit', 'rate': 0.10}   # $0.10 per MMBtu per month
        - {'type': 'fixed', 'amount': 500000}  # One-time $500K fee
    
    injection_fee : float, optional
        Fee per injection event in dollars (default: 0)
        Example: 5000  # $5,000 each time you inject
    
    withdrawal_fee : float, optional
        Fee per withdrawal event in dollars (default: 0)
        Example: 5000  # $5,000 each time you withdraw
    
    transport_to : float, optional
        Transportation cost to storage facility per trip in dollars (default: 0)
        Example: 30000  # $30,000 per trip to facility
    
    transport_from : float, optional
        Transportation cost from storage facility per trip in dollars (default: 0)
        Example: 30000  # $30,000 per trip from facility
    
    price_function : function, optional
        Function to estimate price for a date (default: uses estimate_price)
        Should take a date and return a price
    
    Returns:
    --------
    float
        Contract value in dollars
        Positive value = profitable contract
        Negative value = unprofitable contract
    
    Raises:
    -------
    ValueError
        If inputs are invalid (dates out of order, capacity exceeded, etc.)
    """
    
    # use default price function if not provided
    if price_function is None:
        price_function = estimate_price
    
    print("=" * 70)
    print("STORAGE CONTRACT PRICING")
    print("=" * 70)
    print("\nValidating inputs...")
    
    # Convert dates to datetime
    injection_dates = [pd.to_datetime(d) for d in injection_dates]
    withdrawal_dates = [pd.to_datetime(d) for d in withdrawal_dates]
    
    # Sort dates to ensure chronological order
    injection_sorted = sorted(zip(injection_dates, injection_quantities))
    withdrawal_sorted = sorted(zip(withdrawal_dates, withdrawal_quantities))
    injection_dates, injection_quantities = zip(*injection_sorted) if injection_sorted else ([], [])
    withdrawal_dates, withdrawal_quantities = zip(*withdrawal_sorted) if withdrawal_sorted else ([], [])
    injection_dates = list(injection_dates)
    withdrawal_dates = list(withdrawal_dates)
    injection_quantities = list(injection_quantities)
    withdrawal_quantities = list(withdrawal_quantities)
    
    # Check that lists have same length
    if len(injection_dates) != len(injection_quantities):
        raise ValueError(f"Injection dates ({len(injection_dates)}) and quantities ({len(injection_quantities)}) must have same length")
    
    if len(withdrawal_dates) != len(withdrawal_quantities):
        raise ValueError(f"Withdrawal dates ({len(withdrawal_dates)}) and quantities ({len(withdrawal_quantities)}) must have same length")
    
    # Check that withdrawal dates are after injection dates
    if len(injection_dates) > 0 and len(withdrawal_dates) > 0:
        if min(withdrawal_dates) <= max(injection_dates):
            raise ValueError("Withdrawal dates must be after injection dates")
    
    # Check quantities are positive
    if any(q <= 0 for q in injection_quantities):
        raise ValueError("Injection quantities must be positive")
    if any(q <= 0 for q in withdrawal_quantities):
        raise ValueError("Withdrawal quantities must be positive")
    
    # Check total injection doesn't exceed storage capacity
    total_injection = sum(injection_quantities)
    if total_injection > max_storage:
        raise ValueError(f"Total injection ({total_injection:,.0f} MMBtu) exceeds max storage ({max_storage:,.0f} MMBtu)")
    
    # check rates
    if injection_rate <= 0 or withdrawal_rate <= 0:
        raise ValueError("Injection and withdrawal rates must be positive")
    
    print("  ✓ Inputs validated")
    
    # get prices for all dates
    print("\nGetting prices...")
    
    injection_prices = []
    for date in injection_dates:
        price = price_function(date)
        injection_prices.append(price)
        print(f"  Injection on {date.strftime('%Y-%m-%d')}: ${price:.2f}/MMBtu")
    
    withdrawal_prices = []
    for date in withdrawal_dates:
        price = price_function(date)
        withdrawal_prices.append(price)
        print(f"  Withdrawal on {date.strftime('%Y-%m-%d')}: ${price:.2f}/MMBtu")
    
    # calculate purchase costs
    print("\nCalculating purchase costs...")
    
    total_purchase_cost = 0
    for i, (date, quantity, price) in enumerate(zip(injection_dates, injection_quantities, injection_prices)):
        cost = price * quantity
        total_purchase_cost += cost
        print(f"  Injection {i+1}: {quantity:,.0f} MMBtu × ${price:.2f}/MMBtu = ${cost:,.2f}")
    
    print(f"  Total Purchase Cost: ${total_purchase_cost:,.2f}")
    
    # calculate revenue
    print("\nCalculating revenue...")
    
    total_revenue = 0
    for i, (date, quantity, price) in enumerate(zip(withdrawal_dates, withdrawal_quantities, withdrawal_prices)):
        revenue = price * quantity
        total_revenue += revenue
        print(f"  Withdrawal {i+1}: {quantity:,.0f} MMBtu × ${price:.2f}/MMBtu = ${revenue:,.2f}")
    
    print(f"  Total Revenue: ${total_revenue:,.2f}")
    
    # storage costs
    print("\nCalculating storage costs...")
    
    if len(injection_dates) > 0 and len(withdrawal_dates) > 0:
        first_injection = min(injection_dates)
        last_withdrawal = max(withdrawal_dates)
        storage_duration_days = (last_withdrawal - first_injection).days
        storage_duration_months = storage_duration_days / 30.44  # avg days per month
        
        print(f"  Storage period: {first_injection.strftime('%Y-%m-%d')} to {last_withdrawal.strftime('%Y-%m-%d')}")
        print(f"  Duration: {storage_duration_days} days ({storage_duration_months:.2f} months)")
        
        cost_type = storage_cost.get('type', 'monthly')
        
        if cost_type == 'monthly':
            rate = storage_cost.get('rate', 0)
            total_storage_cost = rate * storage_duration_months
            print(f"  Storage cost: ${rate:,.2f}/month × {storage_duration_months:.2f} months = ${total_storage_cost:,.2f}")
        
        elif cost_type == 'per_unit':
            rate = storage_cost.get('rate', 0)
            # simplified - using total injection as avg stored volume
            avg_stored_volume = total_injection
            total_storage_cost = rate * avg_stored_volume * storage_duration_months
            print(f"  Storage cost: ${rate:.2f}/MMBtu/month × {avg_stored_volume:,.0f} MMBtu × {storage_duration_months:.2f} months = ${total_storage_cost:,.2f}")
        
        elif cost_type == 'fixed':
            total_storage_cost = storage_cost.get('amount', 0)
            print(f"  Storage cost (fixed): ${total_storage_cost:,.2f}")
        
        else:
            raise ValueError(f"Unknown storage cost type: {cost_type}")
    else:
        total_storage_cost = 0
        print("  No storage period")
    
    # fees
    print("\nCalculating fees...")
    
    injection_fee_total = len(injection_dates) * injection_fee
    withdrawal_fee_total = len(withdrawal_dates) * withdrawal_fee
    total_fees = injection_fee_total + withdrawal_fee_total
    
    if injection_fee > 0:
        print(f"  Injection fees: {len(injection_dates)} events × ${injection_fee:,.2f} = ${injection_fee_total:,.2f}")
    if withdrawal_fee > 0:
        print(f"  Withdrawal fees: {len(withdrawal_dates)} events × ${withdrawal_fee:,.2f} = ${withdrawal_fee_total:,.2f}")
    if total_fees == 0:
        print("  No injection/withdrawal fees")
    else:
        print(f"  Total Fees: ${total_fees:,.2f}")
    
    # transportation
    print("\nCalculating transportation costs...")
    
    transport_to_total = len(injection_dates) * transport_to
    transport_from_total = len(withdrawal_dates) * transport_from
    total_transport = transport_to_total + transport_from_total
    
    if transport_to > 0:
        print(f"  Transport to facility: {len(injection_dates)} trips × ${transport_to:,.2f} = ${transport_to_total:,.2f}")
    if transport_from > 0:
        print(f"  Transport from facility: {len(withdrawal_dates)} trips × ${transport_from:,.2f} = ${transport_from_total:,.2f}")
    if total_transport == 0:
        print("  No transportation costs")
    else:
        print(f"  Total Transportation: ${total_transport:,.2f}")
    
    # total costs
    print("\nTotal costs breakdown:")
    
    total_costs = (total_purchase_cost + 
                   total_storage_cost + 
                   total_fees + 
                   total_transport)
    
    print(f"  Purchase Cost:    ${total_purchase_cost:>15,.2f}")
    print(f"  Storage Cost:     ${total_storage_cost:>15,.2f}")
    print(f"  Fees:             ${total_fees:>15,.2f}")
    print(f"  Transportation:   ${total_transport:>15,.2f}")
    print(f"  {'-' * 50}")
    print(f"  Total Costs:      ${total_costs:>15,.2f}")
    
    # final contract value
    print("\nContract value:")
    
    contract_value = total_revenue - total_costs
    
    print(f"  Total Revenue:    ${total_revenue:>15,.2f}")
    print(f"  Total Costs:      ${total_costs:>15,.2f}")
    print(f"  {'=' * 50}")
    print(f"  Contract Value:   ${contract_value:>15,.2f}")
    
    if contract_value > 0:
        print(f"\n  ✓ Contract is PROFITABLE")
    elif contract_value < 0:
        print(f"\n  ✗ Contract is UNPROFITABLE")
    else:
        print(f"\n  = Contract is BREAK-EVEN")
    
    print("\n" + "=" * 70)
    
    return contract_value

# test cases
if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("TESTING STORAGE CONTRACT PRICING MODEL")
    print("=" * 70)
    
    # test 1: simple case
    print("\n" + "-" * 70)
    print("TEST CASE 1: Simple Single Injection/Withdrawal")
    print("-" * 70)
    print("Buy 1M MMBtu in July, sell in December")
    
    result1 = price_storage_contract(
        injection_dates=['2024-07-15'],
        withdrawal_dates=['2024-12-15'],
        injection_quantities=[1000000],  # 1 million MMBtu
        withdrawal_quantities=[1000000],
        injection_rate=50000,  # 50K MMBtu per day
        withdrawal_rate=50000,
        max_storage=2000000,  # 2M MMBtu capacity
        storage_cost={'type': 'monthly', 'rate': 100000},  # $100K per month
        injection_fee=5000,
        withdrawal_fee=5000,
        transport_to=30000,
        transport_from=30000
    )
    
    print(f"\nTest 1 Complete: Contract Value = ${result1:,.2f}")
    
    # test 2: multiple dates
    print("\n" + "-" * 70)
    print("TEST CASE 2: Multiple Injections/Withdrawals")
    print("-" * 70)
    print("Inject 3 times in summer, withdraw 2 times in winter")
    
    result2 = price_storage_contract(
        injection_dates=['2024-07-01', '2024-08-01', '2024-09-01'],
        withdrawal_dates=['2024-12-01', '2025-01-01'],
        injection_quantities=[500000, 500000, 500000],  # 1.5M total
        withdrawal_quantities=[750000, 750000],  # 1.5M total
        injection_rate=50000,
        withdrawal_rate=50000,
        max_storage=2000000,
        storage_cost={'type': 'per_unit', 'rate': 0.10},  # $0.10 per MMBtu per month
        injection_fee=5000,
        withdrawal_fee=5000,
        transport_to=30000,
        transport_from=30000
    )
    
    print(f"\nTest 2 Complete: Contract Value = ${result2:,.2f}")
    
    # test 3: small contract
    print("\n" + "-" * 70)
    print("TEST CASE 3: Small Contract (Short Storage Period)")
    print("-" * 70)
    print("Small volume, only 1 month storage")
    
    result3 = price_storage_contract(
        injection_dates=['2024-07-15'],
        withdrawal_dates=['2024-08-15'],  # Only 1 month
        injection_quantities=[100000],  # Small volume
        withdrawal_quantities=[100000],
        injection_rate=10000,
        withdrawal_rate=10000,
        max_storage=500000,
        storage_cost={'type': 'fixed', 'amount': 50000},  # Fixed fee
        injection_fee=0,
        withdrawal_fee=0,
        transport_to=0,
        transport_from=0
    )
    
    print(f"\nTest 3 Complete: Contract Value = ${result3:,.2f}")
    
    # summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print(f"Test 1 (Simple):     ${result1:>15,.2f}")
    print(f"Test 2 (Multiple):   ${result2:>15,.2f}")
    print(f"Test 3 (Small):      ${result3:>15,.2f}")
    print("=" * 70)
    print("\nAll tests completed!")
    print("=" * 70)

