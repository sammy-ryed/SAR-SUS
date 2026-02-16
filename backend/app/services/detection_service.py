"""
Detection service for identifying suspicious activities
"""
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
from collections import defaultdict
from sqlalchemy.orm import Session

from ..models.transaction import Transaction
from ..core.config import settings
from ..api.schemas.transaction_schema import SuspiciousActivityGroup


class DetectionService:
    """Service for detecting suspicious transaction patterns"""
    
    @staticmethod
    def detect_high_value_transactions(
        transactions: List[Transaction]
    ) -> List[Tuple[List[Transaction], str]]:
        """
        Detect transactions exceeding high-value threshold
        Returns: List of (transactions, reason) tuples
        """
        suspicious_groups = []
        
        # Group by account
        account_transactions = defaultdict(list)
        for txn in transactions:
            if txn.amount >= settings.HIGH_VALUE_THRESHOLD:
                account_transactions[txn.account_id].append(txn)
        
        for account_id, txns in account_transactions.items():
            total_amount = sum(t.amount for t in txns)
            reason = (
                f"High-value transactions detected: {len(txns)} transaction(s) "
                f"totaling ${total_amount:,.2f}, exceeding threshold of "
                f"${settings.HIGH_VALUE_THRESHOLD:,.2f}"
            )
            suspicious_groups.append((txns, reason))
        
        return suspicious_groups
    
    @staticmethod
    def detect_velocity_anomalies(
        transactions: List[Transaction]
    ) -> List[Tuple[List[Transaction], str]]:
        """
        Detect rapid repeated transactions (velocity check)
        Returns: List of (transactions, reason) tuples
        """
        suspicious_groups = []
        
        # Group by account and sort by date
        account_transactions = defaultdict(list)
        for txn in transactions:
            account_transactions[txn.account_id].append(txn)
        
        for account_id, txns in account_transactions.items():
            # Sort by transaction date
            sorted_txns = sorted(txns, key=lambda x: x.transaction_date)
            
            # Check for multiple transactions within time window
            for i in range(len(sorted_txns)):
                window_transactions = [sorted_txns[i]]
                start_time = sorted_txns[i].transaction_date
                end_time = start_time + timedelta(hours=settings.VELOCITY_TIME_WINDOW_HOURS)
                
                for j in range(i + 1, len(sorted_txns)):
                    if sorted_txns[j].transaction_date <= end_time:
                        window_transactions.append(sorted_txns[j])
                    else:
                        break
                
                if len(window_transactions) >= settings.VELOCITY_COUNT_THRESHOLD:
                    total_amount = sum(t.amount for t in window_transactions)
                    reason = (
                        f"Velocity anomaly: {len(window_transactions)} transactions "
                        f"within {settings.VELOCITY_TIME_WINDOW_HOURS} hours, "
                        f"totaling ${total_amount:,.2f}"
                    )
                    suspicious_groups.append((window_transactions, reason))
                    break  # Only report once per account
        
        return suspicious_groups
    
    @staticmethod
    def detect_structured_amounts(
        transactions: List[Transaction]
    ) -> List[Tuple[List[Transaction], str]]:
        """
        Detect structuring: multiple transactions with similar amounts
        (possible attempt to avoid reporting thresholds)
        Returns: List of (transactions, reason) tuples
        """
        suspicious_groups = []
        tolerance = settings.STRUCTURED_AMOUNT_TOLERANCE
        
        # Group by account
        account_transactions = defaultdict(list)
        for txn in transactions:
            account_transactions[txn.account_id].append(txn)
        
        for account_id, txns in account_transactions.items():
            # Group transactions by similar amounts
            amount_groups = defaultdict(list)
            
            for txn in txns:
                # Round to nearest tolerance value
                bucket = round(txn.amount / tolerance) * tolerance
                amount_groups[bucket].append(txn)
            
            # Check for groups with 3+ transactions
            for bucket, group_txns in amount_groups.items():
                if len(group_txns) >= 3:
                    avg_amount = sum(t.amount for t in group_txns) / len(group_txns)
                    total_amount = sum(t.amount for t in group_txns)
                    reason = (
                        f"Structuring detected: {len(group_txns)} transactions with "
                        f"similar amounts (avg: ${avg_amount:,.2f}), totaling ${total_amount:,.2f}. "
                        f"Possible attempt to avoid reporting thresholds."
                    )
                    suspicious_groups.append((group_txns, reason))
        
        return suspicious_groups
    
    @staticmethod
    def detect_high_risk_recipients(
        transactions: List[Transaction]
    ) -> List[Tuple[List[Transaction], str]]:
        """
        Detect transfers to high-risk recipients
        Returns: List of (transactions, reason) tuples
        """
        suspicious_groups = []
        
        # Group by account
        account_transactions = defaultdict(list)
        for txn in transactions:
            if txn.recipient_name and txn.transaction_type == 'transfer':
                # Check if recipient is high-risk
                for risk_name in settings.HIGH_RISK_RECIPIENTS:
                    if risk_name.lower() in txn.recipient_name.lower():
                        account_transactions[txn.account_id].append(txn)
                        break
        
        for account_id, txns in account_transactions.items():
            recipients = set(t.recipient_name for t in txns if t.recipient_name)
            total_amount = sum(t.amount for t in txns)
            reason = (
                f"High-risk recipient transfers: {len(txns)} transaction(s) "
                f"to {', '.join(recipients)}, totaling ${total_amount:,.2f}"
            )
            suspicious_groups.append((txns, reason))
        
        return suspicious_groups
    
    @staticmethod
    def detect_all_suspicious_activities(
        db: Session
    ) -> List[SuspiciousActivityGroup]:
        """
        Run all detection algorithms and return grouped suspicious activities
        """
        # Get all transactions
        transactions = db.query(Transaction).all()
        
        all_suspicious = []
        seen_accounts = set()
        
        # Run all detection algorithms
        detection_methods = [
            DetectionService.detect_high_value_transactions,
            DetectionService.detect_velocity_anomalies,
            DetectionService.detect_structured_amounts,
            DetectionService.detect_high_risk_recipients
        ]
        
        for method in detection_methods:
            results = method(transactions)
            for txns, reason in results:
                if txns:
                    account_id = txns[0].account_id
                    # Determine pattern type from reason
                    pattern_type = "Unknown"
                    if "High-value" in reason:
                        pattern_type = "High-Value Transactions"
                    elif "Velocity" in reason:
                        pattern_type = "Velocity Anomaly"
                    elif "Structuring" in reason:
                        pattern_type = "Structuring"
                    elif "High-risk" in reason:
                        pattern_type = "High-Risk Recipients"
                    
                    # Mark transactions as suspicious in database
                    transaction_ids = [t.transaction_id for t in txns]
                    for txn in txns:
                        txn.is_suspicious = True
                        txn.suspicion_reason = reason
                    
                    db.commit()
                    
                    # Create activity group
                    group = SuspiciousActivityGroup(
                        account_id=account_id,
                        customer_name=txns[0].customer_name,
                        pattern_type=pattern_type,
                        transaction_ids=transaction_ids,
                        total_amount=sum(t.amount for t in txns),
                        reason=reason,
                        transactions=[t for t in txns]
                    )
                    all_suspicious.append(group)
                    seen_accounts.add(account_id)
        
        return all_suspicious
