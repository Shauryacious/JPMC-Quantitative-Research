# Task 2: Pricing a Commodity Storage Contract - Complete Learning Guide

## Table of Contents
1. [Introduction and Context](#introduction-and-context)
2. [Understanding MMBtu - The Unit of Measurement](#understanding-mmbtu---the-unit-of-measurement)
3. [Understanding Contract Valuation](#understanding-contract-valuation)
4. [The Problem Statement](#the-problem-statement)
5. [Understanding Cash Flows](#understanding-cash-flows)
6. [Input Parameters Explained](#input-parameters-explained)
7. [The Valuation Formula](#the-valuation-formula)
8. [Step-by-Step Implementation Guide](#step-by-step-implementation-guide)
9. [Building the Pricing Function](#building-the-pricing-function)
10. [Testing Your Model](#testing-your-model)
11. [Advanced Considerations](#advanced-considerations)
12. [Resources and Next Steps](#resources-and-next-steps)

---

## Introduction and Context

### What We've Accomplished So Far

In **Task 1**, you learned how to:
- Load and analyze natural gas price data
- Identify seasonal patterns and trends
- Interpolate prices for dates between monthly snapshots
- Extrapolate prices for future dates

**Now**, we're moving from **analysis** to **application** - using that price data to actually **price a financial contract**.

### The Business Context

**The Scenario:**
- You've provided the trading desk with the price data they needed
- A client wants to trade natural gas storage contracts
- The client believes winter will be colder than expected
- They want to **buy gas now** (when prices are lower) and **sell in winter** (when prices are higher)
- Before trading can begin, the desk needs a **pricing model** to determine if the contract is profitable

### What is Contract Pricing?

**Contract pricing** (also called **valuation**) is the process of determining:
- **What is this contract worth?**
- **Is it profitable for us?**
- **What price should we quote to the client?**

Think of it like this: If someone offers to sell you a car, you need to know:
- What you'll pay for it (purchase price)
- What you can sell it for later (sale price)
- What costs you'll incur (insurance, maintenance, etc.)
- **Net value** = Sale price - Purchase price - All costs

The same logic applies to commodity storage contracts!

---

## Understanding MMBtu - The Unit of Measurement

### What is MMBtu?

**MMBtu** stands for **Million British Thermal Units**. It's the standard unit used to measure natural gas quantities in energy trading.

### Breaking It Down

**BTU (British Thermal Unit)** = The amount of energy needed to heat 1 pound of water by 1 degree Fahrenheit.

**MMBtu = Million BTU** = 1,000,000 BTU

**Note:** The "MM" comes from Roman numerals where M = 1,000, so MM = 1,000 × 1,000 = 1,000,000 (one million).

### Why Use MMBtu Instead of Volume?

Natural gas is measured by **energy content** (MMBtu) rather than just volume (cubic feet) because:

1. **Energy content varies**: The same volume of gas can have different energy depending on:
   - Temperature
   - Pressure
   - Gas composition (purity, mix of gases)

2. **Buyers care about energy**: What matters is how much heat/power the gas can produce, not just how much space it takes up

3. **Standardization**: MMBtu provides a consistent way to price gas regardless of physical conditions

### Practical Analogy

Think of it like buying fuel:
- **Volume** (gallons) = How much space the fuel takes up
- **Energy** (MMBtu) = How much work/heat the fuel can produce

You care more about how far you can drive (energy) than just the gallons (volume)!

### Real-World Context

- **1 MMBtu** ≈ The energy needed to heat an average home for about 1 week (rough estimate)
- **Natural gas prices** are typically quoted in **"$ per MMBtu"**
  - Example: $3.50/MMBtu means each million BTU costs $3.50
- **Large contracts** deal with millions of MMBtu
  - Example: 1,000,000 MMBtu at $3.50/MMBtu = $3,500,000

### In Your Pricing Task

Throughout this task, you'll see MMBtu used for:

- **Injection quantities**: How much gas is being stored (in MMBtu)
- **Withdrawal quantities**: How much gas is being sold (in MMBtu)
- **Storage capacity**: Maximum amount that can be stored (in MMBtu)
- **Injection/withdrawal rates**: How fast gas can be moved (MMBtu per day)

**Example in Code:**
```python
injection_quantities = [1000000]  # 1 million MMBtu
withdrawal_quantities = [1000000]  # 1 million MMBtu
max_storage = 2000000  # 2 million MMBtu capacity
injection_rate = 50000  # 50,000 MMBtu per day
```

### Important Notes

1. **No conversion needed**: In your code, treat MMBtu as a regular number - you don't need to convert it
2. **Consistency matters**: Make sure all quantities use the same unit (MMBtu)
3. **Price per unit**: Prices are in "$ per MMBtu", so:
   ```
   Total Cost = Price per MMBtu × Quantity in MMBtu
   ```

### Other Common Units (For Reference)

You might encounter these in other contexts, but **for this task, you only need MMBtu**:

- **Therm** = 100,000 BTU (used in some residential contexts)
- **Dekatherm (Dth)** = 1 MMBtu (same thing, different name)
- **Cubic Feet (cf)** = Volume measurement (requires conversion based on gas quality)
- **Gigajoule (GJ)** = Metric energy unit (1 MMBtu ≈ 1.055 GJ)

### Quick Reference

| Term | Meaning | Example |
|------|---------|---------|
| **BTU** | British Thermal Unit | Energy to heat 1 lb water 1°F |
| **MMBtu** | Million BTU | 1,000,000 BTU |
| **Price** | $ per MMBtu | $3.50/MMBtu |
| **Quantity** | Amount in MMBtu | 1,000,000 MMBtu |
| **Total Value** | Price × Quantity | $3.50 × 1,000,000 = $3,500,000 |

---

## Understanding Contract Valuation

### The Core Concept

**Valuation Formula (Simplified):**
```
Contract Value = Revenue - Costs
```

Where:
- **Revenue** = Money you receive (from selling the commodity)
- **Costs** = All money you pay out (purchase, storage, fees, etc.)

### A Simple Example

Let's break down the example from the task description:

**Scenario:**
- Buy 1 million MMBtu of natural gas in summer at **$2/MMBtu**
- Store it for 4 months
- Sell it in winter at **$3/MMBtu**

**Step 1: Calculate Revenue**
```
Revenue = Sale Price × Quantity
Revenue = $3/MMBtu × 1,000,000 MMBtu = $3,000,000
```

**Step 2: Calculate Purchase Cost**
```
Purchase Cost = Buy Price × Quantity
Purchase Cost = $2/MMBtu × 1,000,000 MMBtu = $2,000,000
```

**Step 3: Calculate Net Value (No Other Costs)**
```
Contract Value = Revenue - Purchase Cost
Contract Value = $3,000,000 - $2,000,000 = $1,000,000
```

**Result:** The contract is worth **$1 million** (profitable!)

### Adding Costs to the Example

Now let's add real-world costs:

**Additional Costs:**
1. **Storage fee**: $100,000 per month × 4 months = $400,000
2. **Injection cost**: $10,000 per 1 million MMBtu = $10,000
3. **Withdrawal cost**: $10,000 per 1 million MMBtu = $10,000
4. **Transportation to facility**: $50,000
5. **Transportation from facility**: $50,000

**Updated Calculation:**
```
Total Costs = Purchase + Storage + Injection + Withdrawal + Transport
Total Costs = $2,000,000 + $400,000 + $10,000 + $10,000 + $50,000 + $50,000
Total Costs = $2,520,000

Contract Value = Revenue - Total Costs
Contract Value = $3,000,000 - $2,520,000 = $480,000
```

**Result:** The contract is still profitable, but worth **$480,000** (less than before due to costs)

### Key Insight

**The contract value represents:**
- How much **profit** (or loss) you expect to make
- The **fair price** at which both parties would be happy to trade
- A **risk assessment** - if value is negative, the contract loses money

---

## The Problem Statement

### Your Mission

Create a **prototype pricing model** that:
1. Takes contract parameters as inputs
2. Uses the price data from Task 1
3. Calculates the contract value
4. Can be tested and validated before production use

### Requirements

1. **Function-based**: Write a function that takes inputs and returns contract value
2. **Generalizable**: Handle multiple injection/withdrawal dates (not just one)
3. **Comprehensive**: Consider ALL cash flows (revenue and all costs)
4. **Testable**: Include test cases with sample inputs
5. **Production-ready foundation**: Code should be clean and well-documented

### What "Prototype" Means

- **Not final production code** - will go through validation and testing
- **Manual oversight** - traders will review results before using
- **Foundation for automation** - eventually may become fully automated
- **Learning exercise** - focus on understanding, not perfection

---

## Understanding Cash Flows

### What are Cash Flows?

**Cash flows** are all the money movements (in and out) associated with a contract.

Think of it like a bank account:
- **Money IN** (positive cash flow) = Revenue
- **Money OUT** (negative cash flow) = Costs

### Types of Cash Flows in Storage Contracts

#### 1. **Injection Cash Flows** (Money Going OUT)

When you **buy and inject** gas into storage:

```
Cash Flow = - (Purchase Price × Quantity) - Injection Fee
```

**Example:**
- Buy 500,000 MMBtu at $2.50/MMBtu
- Injection fee: $5,000
- **Cash Flow = -($2.50 × 500,000) - $5,000 = -$1,255,000**

#### 2. **Storage Cash Flows** (Money Going OUT)

While gas is stored, you pay periodic storage fees:

```
Cash Flow = - (Storage Rate × Time × Stored Volume)
```

**Example:**
- Storage rate: $0.10 per MMBtu per month
- Store 500,000 MMBtu for 3 months
- **Cash Flow = -($0.10 × 3 × 500,000) = -$150,000**

#### 3. **Withdrawal Cash Flows** (Money Coming IN, minus fees)

When you **withdraw and sell** gas:

```
Cash Flow = + (Sale Price × Quantity) - Withdrawal Fee
```

**Example:**
- Sell 500,000 MMBtu at $3.50/MMBtu
- Withdrawal fee: $5,000
- **Cash Flow = +($3.50 × 500,000) - $5,000 = +$1,745,000**

#### 4. **Transportation Cash Flows** (Money Going OUT)

Costs for moving gas to/from storage:

```
Cash Flow = - Transportation Cost (per trip)
```

**Example:**
- Transport to facility: $30,000
- Transport from facility: $30,000
- **Total Cash Flow = -$60,000**

### Net Cash Flow Calculation

```
Total Cash Flow = Sum of All Individual Cash Flows
Contract Value = Total Cash Flow
```

**Positive value** = Profitable contract
**Negative value** = Losing contract

---

## Input Parameters Explained

Your pricing function needs to handle these inputs:

### 1. **Injection Dates**

**What it is:** List of dates when gas is purchased and injected into storage

**Format:** List of date strings or datetime objects
- Example: `['2024-07-15', '2024-08-01']`
- Can be single date or multiple dates

**Why multiple dates?**
- Client might want to buy gas gradually (dollar-cost averaging)
- Storage capacity might be limited, requiring multiple injections
- Market timing - buy when prices are lowest

### 2. **Withdrawal Dates**

**What it is:** List of dates when gas is withdrawn from storage and sold

**Format:** List of date strings or datetime objects
- Example: `['2024-12-15', '2025-01-10']`
- Can be single date or multiple dates

**Why multiple dates?**
- Client might want to sell gradually
- Storage constraints might require multiple withdrawals
- Market timing - sell when prices are highest

**Important:** Withdrawal dates must be **after** injection dates!

### 3. **Prices at Injection/Withdrawal Dates**

**What it is:** The natural gas price on each injection/withdrawal date

**How to get it:**
- Use your price estimation function from Task 1!
- For injection dates: Get price to determine purchase cost
- For withdrawal dates: Get price to determine sale revenue

**Format:** Dictionary or list matching the dates
- Example: `{'2024-07-15': 2.50, '2024-08-01': 2.45}`

### 4. **Injection/Withdrawal Rate**

**What it is:** How much gas can be injected or withdrawn per day

**Units:** MMBtu per day

**Why it matters:**
- Storage facilities have physical limits
- You can't inject/withdraw infinite amounts instantly
- Affects timing - if rate is low, you need more days to inject/withdraw

**Example:**
- Rate = 50,000 MMBtu/day
- To inject 500,000 MMBtu: Need 10 days
- If injection starts July 1, it finishes July 10

### 5. **Maximum Storage Volume**

**What it is:** The maximum amount of gas that can be stored at once

**Units:** MMBtu

**Why it matters:**
- Physical constraint of the storage facility
- Prevents over-injection
- Must check: Total injected ≤ Maximum storage

**Example:**
- Max storage = 1,000,000 MMBtu
- If you try to inject 1,500,000 MMBtu, you'll exceed capacity (error!)

### 6. **Storage Costs**

**What it is:** The cost of storing gas over time

**Can be specified in different ways:**
- **Fixed monthly fee**: $X per month
- **Per-unit fee**: $X per MMBtu per month
- **Total fixed fee**: $X for entire storage period

**Format:** Depends on your implementation
- Example 1: `{'type': 'monthly', 'rate': 100000}` (per month)
- Example 2: `{'type': 'per_unit', 'rate': 0.10}` (per MMBtu per month)
- Example 3: `{'type': 'fixed', 'amount': 500000}` (one-time fee)

### 7. **Injection/Withdrawal Fees** (Optional but common)

**What it is:** One-time fees charged when injecting or withdrawing

**Format:** 
- Injection fee: $X per injection event (or per MMBtu)
- Withdrawal fee: $X per withdrawal event (or per MMBtu)

**Example:**
- Injection fee: $5,000 per injection
- Withdrawal fee: $5,000 per withdrawal
- If 3 injections and 2 withdrawals: Total = $25,000

### 8. **Transportation Costs** (Optional but common)

**What it is:** Cost to transport gas to/from storage facility

**Format:**
- Transport to facility: $X per trip
- Transport from facility: $X per trip

**Example:**
- Transport to: $30,000 per trip
- Transport from: $30,000 per trip
- If 2 trips each: Total = $120,000

---

## The Valuation Formula

### Complete Formula Breakdown

```
Contract Value = Total Revenue - Total Costs

Where:

Total Revenue = Σ (Withdrawal Price_i × Withdrawal Quantity_i)
  (Sum over all withdrawal dates)

Total Costs = Purchase Costs + Storage Costs + Fee Costs + Transport Costs

Purchase Costs = Σ (Injection Price_i × Injection Quantity_i)
  (Sum over all injection dates)

Storage Costs = Calculate based on storage duration and volume
  (Depends on storage cost structure)

Fee Costs = Injection Fees + Withdrawal Fees
  (One-time fees per event)

Transport Costs = Transport To + Transport From
  (Per trip costs)
```

### Step-by-Step Calculation Process

#### Step 1: Validate Inputs
- Check that withdrawal dates are after injection dates
- Check that total injection volume ≤ maximum storage
- Check that dates are valid
- Check that quantities are positive

#### Step 2: Get Prices
- Use Task 1 function to get prices for all injection dates
- Use Task 1 function to get prices for all withdrawal dates

#### Step 3: Calculate Purchase Costs
```
For each injection date:
  Purchase Cost_i = Injection Price_i × Injection Quantity_i
Total Purchase Cost = Sum of all Purchase Cost_i
```

#### Step 4: Calculate Storage Costs
```
Determine storage period (first injection to last withdrawal)
Calculate storage duration (in months or days)
Apply storage cost formula based on cost structure
```

#### Step 5: Calculate Revenue
```
For each withdrawal date:
  Revenue_i = Withdrawal Price_i × Withdrawal Quantity_i
Total Revenue = Sum of all Revenue_i
```

#### Step 6: Calculate Fees
```
Injection Fees = Number of injections × Fee per injection
Withdrawal Fees = Number of withdrawals × Fee per withdrawal
Total Fees = Injection Fees + Withdrawal Fees
```

#### Step 7: Calculate Transportation Costs
```
Transport To = Number of injection trips × Cost per trip
Transport From = Number of withdrawal trips × Cost per trip
Total Transport = Transport To + Transport From
```

#### Step 8: Calculate Final Value
```
Contract Value = Total Revenue - Total Purchase Costs 
                 - Total Storage Costs - Total Fees 
                 - Total Transport Costs
```

---

## Step-by-Step Implementation Guide

### Phase 1: Design Your Function Signature

**Think about:**
- What parameters do you need?
- What should the function return?
- How will you handle optional parameters?

**Example Function Signature:**
```python
def price_storage_contract(
    injection_dates,      # List of dates
    withdrawal_dates,     # List of dates
    injection_quantities, # List of quantities (MMBtu)
    withdrawal_quantities,# List of quantities (MMBtu)
    injection_rate,       # MMBtu per day
    withdrawal_rate,      # MMBtu per day
    max_storage,          # Maximum MMBtu
    storage_cost,         # Cost structure (dict)
    injection_fee=0,      # Optional: $ per injection
    withdrawal_fee=0,     # Optional: $ per withdrawal
    transport_to=0,       # Optional: $ per trip to facility
    transport_from=0,     # Optional: $ per trip from facility
    price_function=None   # Your Task 1 price estimation function
):
    """
    Calculate the value of a natural gas storage contract.
    
    Returns:
        float: Contract value in dollars
    """
    pass
```

### Phase 2: Input Validation

**Check for errors before calculating:**

```python
# 1. Check date order
if min(withdrawal_dates) <= max(injection_dates):
    raise ValueError("Withdrawal dates must be after injection dates")

# 2. Check quantities match dates
if len(injection_dates) != len(injection_quantities):
    raise ValueError("Injection dates and quantities must have same length")

# 3. Check total volume
total_injection = sum(injection_quantities)
if total_injection > max_storage:
    raise ValueError(f"Total injection ({total_injection}) exceeds max storage ({max_storage})")

# 4. Check quantity balance (optional but good practice)
total_withdrawal = sum(withdrawal_quantities)
if abs(total_withdrawal - total_injection) > 0.01:  # Allow small rounding
    print(f"Warning: Injection ({total_injection}) != Withdrawal ({total_withdrawal})")
```

### Phase 3: Get Prices

**Use your Task 1 function:**

```python
# Get prices for injection dates
injection_prices = []
for date in injection_dates:
    price = price_function(date)  # Your Task 1 function
    injection_prices.append(price)

# Get prices for withdrawal dates
withdrawal_prices = []
for date in withdrawal_dates:
    price = price_function(date)
    withdrawal_prices.append(price)
```

### Phase 4: Calculate Purchase Costs

```python
total_purchase_cost = 0
for i in range(len(injection_dates)):
    cost = injection_prices[i] * injection_quantities[i]
    total_purchase_cost += cost
```

### Phase 5: Calculate Storage Costs

**This depends on your storage cost structure:**

```python
# Determine storage period
first_injection = min(injection_dates)
last_withdrawal = max(withdrawal_dates)
storage_duration_days = (last_withdrawal - first_injection).days
storage_duration_months = storage_duration_days / 30.44  # Average days per month

# Calculate based on cost type
if storage_cost['type'] == 'monthly':
    total_storage_cost = storage_cost['rate'] * storage_duration_months
elif storage_cost['type'] == 'per_unit':
    # Average stored volume over time (simplified)
    avg_stored_volume = total_injection  # Simplified
    total_storage_cost = storage_cost['rate'] * avg_stored_volume * storage_duration_months
elif storage_cost['type'] == 'fixed':
    total_storage_cost = storage_cost['amount']
```

### Phase 6: Calculate Revenue

```python
total_revenue = 0
for i in range(len(withdrawal_dates)):
    revenue = withdrawal_prices[i] * withdrawal_quantities[i]
    total_revenue += revenue
```

### Phase 7: Calculate Fees

```python
injection_fee_total = len(injection_dates) * injection_fee
withdrawal_fee_total = len(withdrawal_dates) * withdrawal_fee
total_fees = injection_fee_total + withdrawal_fee_total
```

### Phase 8: Calculate Transportation

```python
transport_to_total = len(injection_dates) * transport_to
transport_from_total = len(withdrawal_dates) * transport_from
total_transport = transport_to_total + transport_from_total
```

### Phase 9: Calculate Final Value

```python
contract_value = (total_revenue - 
                  total_purchase_cost - 
                  total_storage_cost - 
                  total_fees - 
                  total_transport)

return contract_value
```

---

## Building the Pricing Function

### Complete Function Template

Here's a complete template you can build upon:

```python
import pandas as pd
from datetime import datetime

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
    Price a natural gas storage contract.
    
    Parameters:
    -----------
    injection_dates : list
        List of dates (strings or datetime) when gas is injected
    withdrawal_dates : list
        List of dates (strings or datetime) when gas is withdrawn
    injection_quantities : list
        List of quantities (MMBtu) to inject on each date
    withdrawal_quantities : list
        List of quantities (MMBtu) to withdraw on each date
    injection_rate : float
        Maximum injection rate (MMBtu per day)
    withdrawal_rate : float
        Maximum withdrawal rate (MMBtu per day)
    max_storage : float
        Maximum storage capacity (MMBtu)
    storage_cost : dict
        Storage cost structure, e.g., {'type': 'monthly', 'rate': 100000}
    injection_fee : float, optional
        Fee per injection event (default: 0)
    withdrawal_fee : float, optional
        Fee per withdrawal event (default: 0)
    transport_to : float, optional
        Transportation cost to facility per trip (default: 0)
    transport_from : float, optional
        Transportation cost from facility per trip (default: 0)
    price_function : function, optional
        Function to get price for a date (from Task 1)
    
    Returns:
    --------
    float
        Contract value in dollars
    """
    
    # Convert dates to datetime if needed
    injection_dates = [pd.to_datetime(d) for d in injection_dates]
    withdrawal_dates = [pd.to_datetime(d) for d in withdrawal_dates]
    
    # VALIDATION
    # ... (add validation code here)
    
    # GET PRICES
    # ... (use price_function to get prices)
    
    # CALCULATE COSTS AND REVENUE
    # ... (implement calculation logic)
    
    # RETURN VALUE
    return contract_value
```

### Integration with Task 1

**You need to import and use your Task 1 price estimation function:**

```python
# Option 1: Import from Task 1 file
from task_1_price_estimation import estimate_price

# Option 2: Define it in the same file
def estimate_price(date):
    # Your Task 1 implementation
    pass

# Use in pricing function
injection_prices = [estimate_price(date) for date in injection_dates]
```

---

## Testing Your Model

### Why Testing is Critical

- **Verify correctness**: Make sure calculations are right
- **Catch errors**: Find bugs before production
- **Build confidence**: Know your model works
- **Documentation**: Examples show how to use the function

### Test Case 1: Simple Single Injection/Withdrawal

```python
# Test Case 1: Simple scenario
injection_dates = ['2024-07-15']
withdrawal_dates = ['2024-12-15']
injection_quantities = [1000000]  # 1 million MMBtu
withdrawal_quantities = [1000000]

# Assume prices: $2.50 injection, $3.50 withdrawal
# Storage: 5 months at $100K/month = $500K
# Expected: ($3.50 - $2.50) * 1M - $500K = $500K

result = price_storage_contract(
    injection_dates=injection_dates,
    withdrawal_dates=withdrawal_dates,
    injection_quantities=injection_quantities,
    withdrawal_quantities=withdrawal_quantities,
    injection_rate=50000,
    withdrawal_rate=50000,
    max_storage=2000000,
    storage_cost={'type': 'monthly', 'rate': 100000},
    price_function=estimate_price
)

print(f"Test 1 Result: ${result:,.2f}")
print(f"Expected: ~$500,000 (without fees)")
```

### Test Case 2: Multiple Injections/Withdrawals

```python
# Test Case 2: Multiple dates
injection_dates = ['2024-07-01', '2024-08-01', '2024-09-01']
withdrawal_dates = ['2024-12-01', '2025-01-01']
injection_quantities = [500000, 500000, 500000]  # 1.5M total
withdrawal_quantities = [750000, 750000]  # 1.5M total

result = price_storage_contract(
    injection_dates=injection_dates,
    withdrawal_dates=withdrawal_dates,
    injection_quantities=injection_quantities,
    withdrawal_quantities=withdrawal_quantities,
    injection_rate=50000,
    withdrawal_rate=50000,
    max_storage=2000000,
    storage_cost={'type': 'per_unit', 'rate': 0.10},  # $0.10 per MMBtu per month
    injection_fee=5000,
    withdrawal_fee=5000,
    transport_to=30000,
    transport_from=30000,
    price_function=estimate_price
)

print(f"Test 2 Result: ${result:,.2f}")
```

### Test Case 3: Edge Cases

```python
# Test Case 3: Very small contract
injection_dates = ['2024-07-15']
withdrawal_dates = ['2024-08-15']  # Only 1 month storage
injection_quantities = [100000]  # Small volume
withdrawal_quantities = [100000]

result = price_storage_contract(
    injection_dates=injection_dates,
    withdrawal_dates=withdrawal_dates,
    injection_quantities=injection_quantities,
    withdrawal_quantities=withdrawal_quantities,
    injection_rate=10000,
    withdrawal_rate=10000,
    max_storage=500000,
    storage_cost={'type': 'fixed', 'amount': 50000},
    price_function=estimate_price
)

print(f"Test 3 Result: ${result:,.2f}")
```

### Test Case 4: Negative Value (Unprofitable)

```python
# Test Case 4: Unprofitable scenario (high storage costs)
# This should return negative value
injection_dates = ['2024-07-15']
withdrawal_dates = ['2024-12-15']
injection_quantities = [1000000]
withdrawal_quantities = [1000000]

# Very high storage cost
result = price_storage_contract(
    injection_dates=injection_dates,
    withdrawal_dates=withdrawal_dates,
    injection_quantities=injection_quantities,
    withdrawal_quantities=withdrawal_quantities,
    injection_rate=50000,
    withdrawal_rate=50000,
    max_storage=2000000,
    storage_cost={'type': 'monthly', 'rate': 500000},  # Very high!
    price_function=estimate_price
)

print(f"Test 4 Result: ${result:,.2f}")
print("Should be negative (unprofitable)")
```

### Validation Checklist

After running tests, verify:
- [ ] Positive values for profitable scenarios
- [ ] Negative values for unprofitable scenarios
- [ ] Calculations match manual calculations
- [ ] Error handling works (invalid dates, exceeded capacity, etc.)
- [ ] Multiple injection/withdrawal dates work correctly
- [ ] Different storage cost structures work

---

## Advanced Considerations

### 1. Handling Rate Constraints

**Problem:** If injection/withdrawal rate is limited, you might need multiple days.

**Solution:**
```python
# Calculate days needed for injection
def calculate_injection_days(quantity, rate):
    days = quantity / rate
    return int(np.ceil(days))  # Round up

# Check if dates allow enough time
injection_days_needed = sum([calculate_injection_days(q, injection_rate) 
                            for q in injection_quantities])
```

### 2. Storage Volume Tracking

**Problem:** Need to track how much is stored at any time.

**Solution:**
```python
# Create timeline of storage events
storage_timeline = []
for date, qty in zip(injection_dates, injection_quantities):
    storage_timeline.append({'date': date, 'type': 'inject', 'quantity': qty})
for date, qty in zip(withdrawal_dates, withdrawal_quantities):
    storage_timeline.append({'date': date, 'type': 'withdraw', 'quantity': qty})

# Sort by date and calculate storage at each point
storage_timeline.sort(key=lambda x: x['date'])
current_storage = 0
for event in storage_timeline:
    if event['type'] == 'inject':
        current_storage += event['quantity']
    else:
        current_storage -= event['quantity']
    
    # Check capacity
    if current_storage > max_storage:
        raise ValueError("Storage capacity exceeded")
```

### 3. Partial Storage Periods

**Problem:** Storage costs might need prorating for partial months.

**Solution:**
```python
# Calculate exact storage duration
days_stored = (last_withdrawal - first_injection).days
months_stored = days_stored / 30.44  # Or use actual month lengths

# Prorate monthly costs
if storage_cost['type'] == 'monthly':
    cost = storage_cost['rate'] * months_stored
```

### 4. Price Uncertainty

**Future Consideration:** In real trading, prices are uncertain. You might want to:
- Use probability distributions
- Calculate expected value
- Consider worst-case scenarios
- Add risk adjustments

**For now:** Use your Task 1 price estimates as "expected prices"

---

## Resources and Next Steps

### Key Concepts to Master

1. **Cash Flow Analysis**: Understanding money in vs. money out
2. **Time Value of Money**: (Not needed here since interest rates = 0, but important in real finance)
3. **Contract Valuation**: How to price financial instruments
4. **Risk Management**: Understanding when contracts are profitable vs. risky

### Recommended Learning

1. **Financial Modeling**: Learn how to build valuation models
2. **Python Best Practices**: Clean code, documentation, testing
3. **Derivatives Pricing**: Similar concepts apply to options, futures, etc.
4. **Energy Markets**: Understand natural gas market dynamics

### Next Steps After This Task

1. **Model Validation**: Test with real market data
2. **Sensitivity Analysis**: How does value change with different inputs?
3. **Risk Metrics**: Add risk measures (VaR, stress testing)
4. **Production Integration**: Work with engineering to deploy

### Questions to Guide Your Learning

1. What happens if prices change dramatically? How does that affect contract value?
2. How would you modify the model if interest rates weren't zero?
3. What additional risks should be considered in real trading?
4. How would you explain the contract value to a client?
5. What if the client wants to inject/withdraw gradually over time?

---

## Conclusion

This task teaches you:
- **Financial modeling**: Building pricing models from scratch
- **Cash flow analysis**: Understanding all money movements
- **Practical application**: Using data analysis to solve real business problems
- **Software development**: Writing clean, testable, documented code

**Remember:**
- Start simple, then add complexity
- Test thoroughly with multiple scenarios
- Document your assumptions
- Think about edge cases
- This is a learning exercise - focus on understanding!

**The goal:** Build a working pricing model that traders can use to evaluate storage contracts and make informed trading decisions.

Good luck! 🚀

