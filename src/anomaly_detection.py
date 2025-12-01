# src/anomaly_detection.py

import pandas as pd

def detect_delays(df):
    """
    Identifies orders with delays based on actual vs estimated time.
    """
    delayed_orders = df[df['delay_flag'] == 1]
    return delayed_orders

def detect_stock_issues(df):
    """
    Identifies orders potentially affected by stock issues.
    """
    stock_issue_orders = df[df['stock_issue_flag'] == 1]
    return stock_issue_orders