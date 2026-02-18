"""
Finance Logic Module
Contains functions for bank reconciliation and payment processing.
"""

import pandas as pd
from datetime import datetime
import os

try:
    from fuzzywuzzy import fuzz
    FUZZY_AVAILABLE = True
except ImportError:
    FUZZY_AVAILABLE = False


def reconcile_data(bank_df: pd.DataFrame, invoice_df: pd.DataFrame, fuzzy_threshold: int = 70) -> pd.DataFrame:
    """
    Match invoices to bank transactions using fuzzy string matching.
    
    Args:
        bank_df: DataFrame with bank statement data (must have 'Description' column)
        invoice_df: DataFrame with invoice data (must have 'Client_Name' column)
        fuzzy_threshold: Minimum fuzzy match score (0-100) to consider a match
        
    Returns:
        DataFrame with reconciliation results including 'Match_Status' column
    """
    results = []
    
    for _, invoice in invoice_df.iterrows():
        client_name = str(invoice.get('Client_Name', '')).lower().strip()
        invoice_id = invoice.get('Invoice_ID', '')
        amount_due = invoice.get('Amount_Due', 0)
        status = invoice.get('Status', '')
        
        best_match = None
        best_score = 0
        match_status = 'No Match'
        matched_description = ''
        matched_amount = None
        matched_date = None
        
        for _, bank_row in bank_df.iterrows():
            description = str(bank_row.get('Description', '')).lower().strip()
            
            # Check for exact match (client name contained in description)
            if client_name in description or description in client_name:
                match_status = 'Exact'
                matched_description = bank_row.get('Description', '')
                matched_amount = bank_row.get('Amount', 0)
                matched_date = bank_row.get('Date', '')
                best_score = 100
                break
            
            # Check for fuzzy match
            if FUZZY_AVAILABLE:
                # Use partial ratio for better substring matching
                score = fuzz.partial_ratio(client_name, description)
                if score > best_score and score >= fuzzy_threshold:
                    best_score = score
                    best_match = bank_row
            else:
                # Simple containment check for individual words
                client_words = set(client_name.split())
                desc_words = set(description.split())
                common_words = client_words & desc_words
                if len(common_words) >= 1 and len(common_words) / len(client_words) > 0.5:
                    score = int((len(common_words) / len(client_words)) * 100)
                    if score > best_score:
                        best_score = score
                        best_match = bank_row
        
        # If no exact match but fuzzy match found
        if match_status == 'No Match' and best_match is not None:
            match_status = 'Fuzzy'
            matched_description = best_match.get('Description', '')
            matched_amount = best_match.get('Amount', 0)
            matched_date = best_match.get('Date', '')
        
        results.append({
            'Invoice_ID': invoice_id,
            'Client_Name': invoice.get('Client_Name', ''),
            'Amount_Due': amount_due,
            'Invoice_Status': status,
            'Match_Status': match_status,
            'Match_Score': best_score,
            'Matched_Description': matched_description,
            'Matched_Amount': matched_amount,
            'Matched_Date': matched_date
        })
    
    return pd.DataFrame(results)


def get_unmatched_transactions(bank_df: pd.DataFrame, reconciled_df: pd.DataFrame) -> pd.DataFrame:
    """
    Get bank transactions that were not matched to any invoice.
    
    Args:
        bank_df: Original bank statement DataFrame
        reconciled_df: Reconciliation results DataFrame
        
    Returns:
        DataFrame of unmatched bank transactions
    """
    matched_descriptions = set(reconciled_df[reconciled_df['Match_Status'] != 'No Match']['Matched_Description'].values)
    
    unmatched = bank_df[~bank_df['Description'].isin(matched_descriptions)].copy()
    unmatched['Status'] = 'Unmatched'
    
    return unmatched


def process_supplier_payments(invoice_df: pd.DataFrame, output_dir: str) -> tuple[str, pd.DataFrame]:
    """
    Process pending supplier payments and save to CSV.
    
    Args:
        invoice_df: DataFrame with invoice data
        output_dir: Directory to save the processed payments CSV
        
    Returns:
        Tuple of (output_filepath, processed_payments_df)
    """
    # Filter for payable invoices (Pending or Partial status)
    payable_statuses = ['Pending', 'Partial', 'Overdue']
    payments_to_process = invoice_df[invoice_df['Status'].isin(payable_statuses)].copy()
    
    # Add processing metadata
    payments_to_process['Processing_Date'] = datetime.now().strftime('%Y-%m-%d')
    payments_to_process['Processing_Time'] = datetime.now().strftime('%H:%M:%S')
    payments_to_process['Payment_Status'] = 'Queued for Payment'
    payments_to_process['Priority'] = payments_to_process['Status'].map({
        'Overdue': 'High',
        'Pending': 'Normal',
        'Partial': 'Normal'
    })
    
    # Sort by priority and amount
    priority_order = {'High': 0, 'Normal': 1}
    payments_to_process['Priority_Order'] = payments_to_process['Priority'].map(priority_order)
    payments_to_process = payments_to_process.sort_values(
        by=['Priority_Order', 'Amount_Due'], 
        ascending=[True, False]
    ).drop(columns=['Priority_Order'])
    
    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate filename with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'supplier_payments_{timestamp}.csv'
    filepath = os.path.join(output_dir, filename)
    
    # Save to CSV
    payments_to_process.to_csv(filepath, index=False)
    
    return filepath, payments_to_process


def get_reconciliation_summary(reconciled_df: pd.DataFrame) -> dict:
    """
    Generate summary statistics for reconciliation results.
    
    Args:
        reconciled_df: DataFrame with reconciliation results
        
    Returns:
        Dictionary with summary statistics
    """
    total_invoices = len(reconciled_df)
    exact_matches = len(reconciled_df[reconciled_df['Match_Status'] == 'Exact'])
    fuzzy_matches = len(reconciled_df[reconciled_df['Match_Status'] == 'Fuzzy'])
    no_matches = len(reconciled_df[reconciled_df['Match_Status'] == 'No Match'])
    
    matched_amount = reconciled_df[reconciled_df['Match_Status'] != 'No Match']['Amount_Due'].sum()
    unmatched_amount = reconciled_df[reconciled_df['Match_Status'] == 'No Match']['Amount_Due'].sum()
    
    return {
        'total_invoices': total_invoices,
        'exact_matches': exact_matches,
        'fuzzy_matches': fuzzy_matches,
        'no_matches': no_matches,
        'match_rate': (exact_matches + fuzzy_matches) / total_invoices * 100 if total_invoices > 0 else 0,
        'matched_amount': matched_amount,
        'unmatched_amount': unmatched_amount
    }
