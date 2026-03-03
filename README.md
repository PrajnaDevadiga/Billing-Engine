# Subscription Billing & Status Evaluation Engine

## Project Overview

This Python-based billing engine processes subscription and usage data to calculate monthly charges, evaluate subscription status, and generate billing outputs. The system applies business rules to determine billing amounts and subscription status transitions based on usage patterns. 

## Business Rules Explanation

### Usage Aggregation
- Total data usage per subscription is aggregated for the target month (March 2024)
- Invalid usage records (invalid dates, missing data) are skipped and logged
- Subscriptions with no usage records default to 0 GB usage

##### Logging Strategy

The application uses Python's built-in logging module with:

- INFO: General processing steps and summaries
- WARNING: Invalid or skipped records
- ERROR: Unexpected processing errors

### Billing Rules
1. **Within Limit**: If usage ≤ usage_limit_gb → total bill = monthly_fee
2. **Overage Charges**: If usage > usage_limit_gb:
   - overage_gb = usage - usage_limit_gb
   - overage_charge = overage_gb × 10
   - total bill = monthly_fee + overage_charge
3. **Suspended Subscriptions**: If status = SUSPENDED → bill only monthly_fee (no overage charges)
4. **Cancelled Subscriptions**: If status = CANCELLED → bill = 0

### Status Evaluation Rules
1. **High Usage Suspension**: If usage > 150% of usage_limit_gb → final_status = SUSPENDED
2. **Reactivation**: If previous status was SUSPENDED and usage ≤ limit → final_status = ACTIVE
3. **Cancelled Status**: CANCELLED status must never change

## Project Structure

```
project/
│── data/
│   ├── subscriptions.csv
│   ├── usage.csv
│
│── src/
│   ├── loader.py              # CSV data loading and validation
│   ├── usage_aggregator.py    # Usage aggregation logic
│   ├── billing_engine.py      # Billing calculation logic
│   ├── status_engine.py       # Status evaluation logic
│   ├── reporter.py            # Output file generation
│   └── main.py                # Main orchestrator
│
│── tests/
│   ├── test_billing_engine.py
│   ├── test_status_engine.py
│   ├── test_usage_aggregator.py
│
│── logs/
│   └── billing.log
│
│── billing_output.csv         # Generated billing output
│── billing_summary.json       # Generated summary metrics
│── README.md
```

## How to Run the Application

### Prerequisites
- Python 3.7 or higher
- No external dependencies required (uses only standard library)

### Running the Application

1. Ensure data files are in the `data/` directory:
   - `data/subscriptions.csv`
   - `data/usage.csv`

2. Run the main script:
   ```bash
   python src/main.py
   ```

3. Output files will be generated in the project root:
   - `billing_output.csv` - Detailed billing records for each subscription
   - `billing_summary.json` - Aggregated metrics and summary statistics

4. Logs will be written to:
   - `logs/billing.log` - Application logs with processing details

## How to Run Unit Tests

### Using unittest (built-in)
```bash
python -m unittest discover tests
```

### Running specific test files
```bash
python -m unittest tests.test_billing_engine
python -m unittest tests.test_status_engine
python -m unittest tests.test_usage_aggregator
```

### Running with verbose output
```bash
python -m unittest discover tests -v
```

### Using pytest (if installed)
```bash
pytest tests/
```

## Assumptions Made

1. **Date Format**: All dates in CSV files are expected in `YYYY-MM-DD` format
2. **Processing Month**: The system processes usage data for March 2024 only
3. **Cancelled Subscriptions**: CANCELLED subscriptions are excluded from billing output (bill = 0)
4. **Missing Usage**: Subscriptions without usage records are assumed to have 0 GB usage
5. **Numeric Defaults**: Missing or invalid numeric values default to 0
6. **Status Case**: Status values are case-insensitive (converted to uppercase internally)
7. **Overage Rate**: Overage charges are fixed at $10 per GB over the limit
8. **Status Threshold**: The 150% threshold for suspension is exclusive (> 150%, not ≥ 150%)

## Edge Cases Handled

1. **Invalid Dates**: Usage records with invalid dates are skipped and logged
2. **Missing Fields**: Missing subscription_id or required fields cause records to be skipped
3. **Negative Usage**: Negative usage values are corrected to 0
4. **Out-of-Range Dates**: Usage records outside March 2024 are filtered out
5. **Zero Usage Limit**: Edge case handling for subscriptions with 0 GB limit
6. **Exact Boundary Values**: Proper handling of exact 150% threshold (exclusive comparison)
7. **Empty Data Files**: Graceful handling of empty or missing data files
8. **Division by Zero**: Protection against division by zero in status evaluation
9. **Multiple Usage Records**: Proper aggregation of multiple usage records per subscription
10. **Status Transitions**: Correct handling of all status transition scenarios

## Input Data Format

### subscriptions.csv
- `subscription_id` (required): Unique subscription identifier
- `customer_id`: Customer identifier
- `plan`: Plan name (BASIC, STANDARD, PREMIUM)
- `monthly_fee`: Monthly subscription fee (numeric)
- `usage_limit_gb`: Monthly usage limit in GB (numeric)
- `status`: Current status (ACTIVE, SUSPENDED, CANCELLED)
- `start_date`: Subscription start date (YYYY-MM-DD)
- `end_date`: Subscription end date (YYYY-MM-DD, optional)

### usage.csv
- `subscription_id` (required): Subscription identifier
- `usage_date` (required): Date of usage (YYYY-MM-DD)
- `data_used_gb`: Data used in GB (numeric)

## Output Format

### billing_output.csv
Columns:
- `subscription_id`
- `customer_id`
- `plan`
- `total_usage_gb`
- `overage_gb`
- `total_bill`
- `final_status`

### billing_summary.json
Metrics:
- `total_subscriptions`: Total number of subscriptions processed
- `active_subscriptions`: Count of subscriptions with ACTIVE status
- `suspended_subscriptions`: Count of subscriptions with SUSPENDED status
- `cancelled_subscriptions`: Count of subscriptions with CANCELLED status
- `total_revenue`: Sum of all bills
- `average_bill`: Average bill amount

## Error Handling & Logging

- All errors are logged to `logs/billing.log` with timestamps
- Invalid records are skipped with warning messages
- Application continues processing even if individual records fail
- File I/O errors are caught and logged before application exit
- Logging includes both file output and console output

## Testing Coverage

The project includes comprehensive unit tests covering:

1. **Billing Logic Tests**:
   - `test_bill_without_overage`
   - `test_bill_with_overage`
   - `test_suspended_subscription_billing`
   - `test_cancelled_subscription_billing`

2. **Status Evaluation Tests**:
   - `test_active_to_suspended_transition`
   - `test_suspended_to_active_transition`
   - `test_cancelled_status_unchanged`

3. **Usage Aggregation Tests**:
   - `test_multiple_usage_records`
   - `test_no_usage_records`
   - `test_invalid_usage_dates`

All tests follow the naming conventions specified in the requirements and provide comprehensive coverage of core business logic.

## Code Quality

- Modular design with separation of concerns
- Comprehensive error handling
- Detailed logging throughout
- Type hints for better code clarity
- Docstrings for all functions
- Clean, readable, and maintainable code structure
