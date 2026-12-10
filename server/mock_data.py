"""
Mock data for the Factory Inventory Management System
This module loads sample data from JSON files for inventory items, orders, demand forecasts, and backlog items.
All data is from September 2025 and includes warehouse, category, and date fields for filtering.
"""

import json
import os
from datetime import datetime

# Get the directory where this file is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')

def load_json_file(filename):
    """Load data from a JSON file in the data directory"""
    filepath = os.path.join(DATA_DIR, filename)
    with open(filepath, 'r') as f:
        return json.load(f)

# Load all datasets from JSON files
inventory_items = load_json_file('inventory.json')
orders = load_json_file('orders.json')
demand_forecasts = load_json_file('demand_forecasts.json')
backlog_items = load_json_file('backlog_items.json')

# Load spending data
spending_data = load_json_file('spending.json')
spending_summary = spending_data['spending_summary']
monthly_spending = spending_data['monthly_spending']
category_spending = spending_data['category_spending']

# Load transactions
recent_transactions = load_json_file('transactions.json')

# Load purchase orders
purchase_orders = load_json_file('purchase_orders.json')

def average_lead_time_days(order_list):
    """Average days between order_date and expected_delivery.

    The data has no supplier lead-time field, so historical orders are the
    only source. Falls back to 14 days if no order has usable dates.
    """
    days = []
    for order in order_list:
        try:
            start = datetime.fromisoformat(order['order_date'])
            end = datetime.fromisoformat(order['expected_delivery'])
        except (KeyError, TypeError, ValueError):
            continue
        days.append((end - start).days)
    return round(sum(days) / len(days)) if days else 14

# Used as the expected delivery window for restocking orders
avg_lead_time_days = average_lead_time_days(orders)

# All data is now loaded from JSON files in the data/ directory
# This allows for easier maintenance and updates of the sample data
