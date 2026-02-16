"""
SAR Narrative Generation Service - Now with LLM Integration
"""
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from sqlalchemy.orm import Session

from ..models.transaction import Transaction
from ..models.sar_narrative import SARNarrative
from ..api.schemas.sar_schema import SARNarrativeCreate
from ..core.config import settings
from .llm_service import llm_service
from .reasoning_trace_service import ReasoningTraceService


class NarrativeService:
    """Service for generating SAR narratives with AI"""
    
    @staticmethod
    def generate_summary(
        transactions: List[Transaction],
        db: Optional[Session] = None,
        sar_id: Optional[int] = None
    ) -> Tuple[str, Optional[Dict]]:
        """
        Generate summary section of SAR narrative using LLM
        
        Returns: (summary_text, reasoning_trace_data)
        """
        if not transactions:
            return "No transactions to summarize.", None
        
        # Prepare data for LLM
        total_amount = sum(t.amount for t in transactions)
        start_date = min(t.transaction_date for t in transactions)
        end_date = max(t.transaction_date for t in transactions)
        
        type_counts = {}
        for t in transactions:
            type_counts[t.transaction_type] = type_counts.get(t.transaction_type, 0) + 1
        
        transactions_data = {
            "account_id": transactions[0].account_id,
            "customer_name": transactions[0].customer_name,
            "transaction_count": len(transactions),
            "total_amount": total_amount,
            "start_date": start_date.strftime('%B %d, %Y'),
            "end_date": end_date.strftime('%B %d, %Y'),
            "transaction_types": ", ".join([f"{count} {ttype}(s)" for ttype, count in type_counts.items()])
        }
        
        # Use LLM to generate summary
        summary, trace_data = llm_service.generate_sar_summary(
            transactions_data,
            enable_trace=settings.ENABLE_REASONING_TRACE
        )
        
        # Save reasoning trace if enabled
        if trace_data and db and sar_id:
            ReasoningTraceService.create_trace(db, sar_id, trace_data)
        
        return summary, trace_data
    
    @staticmethod
    def generate_customer_behavior(transactions: List[Transaction]) -> str:
        """Generate customer behavior analysis"""
        if not transactions:
            return "No customer behavior data available."
        
        account_id = transactions[0].account_id
        customer_name = transactions[0].customer_name
        
        # Analyze transaction types
        type_counts = {}
        for t in transactions:
            type_counts[t.transaction_type] = type_counts.get(t.transaction_type, 0) + 1
        
        type_summary = ", ".join([f"{count} {ttype}(s)" for ttype, count in type_counts.items()])
        
        behavior = (
            f"The account holder, {customer_name} (Account: {account_id}), demonstrated "
            f"unusual transaction patterns inconsistent with typical customer behavior. "
            f"The activity includes {type_summary}. "
            f"Historical account activity suggests this recent pattern represents a "
            f"significant deviation from normal usage. The customer has not provided "
            f"adequate explanation for the sudden change in transaction patterns, raising "
            f"concerns about the legitimate business purpose of these transactions."
        )
        
        return behavior
    
    @staticmethod
    def generate_suspicious_pattern(
        transactions: List[Transaction],
        db: Optional[Session] = None,
        sar_id: Optional[int] = None
    ) -> Tuple[str, Optional[Dict]]:
        """
        Generate suspicious pattern description using LLM
        
        Returns: (pattern_text, reasoning_trace_data)
        """
        if not transactions:
            return "No suspicious patterns identified.", None
        
        # Extract suspicion reasons
        reasons = []
        for t in transactions:
            if t.suspicion_reason and t.suspicion_reason not in reasons:
                reasons.append(t.suspicion_reason)
        
        # Prepare data for LLM
        pattern_data = {
            "patterns": "\n".join([f"- {r}" for r in reasons]) if reasons else "Various suspicious indicators",
            "transaction_count": len(transactions),
            "total_amount": sum(t.amount for t in transactions),
            "accounts": ", ".join(set(t.account_id for t in transactions))
        }
        
        # Use LLM to generate pattern analysis
        pattern, trace_data = llm_service.generate_suspicious_pattern(
            pattern_data,
            enable_trace=settings.ENABLE_REASONING_TRACE
        )
        
        # Save reasoning trace if enabled
        if trace_data and db and sar_id:
            ReasoningTraceService.create_trace(db, sar_id, trace_data)
        
        return pattern, trace_data
    
    @staticmethod
    def generate_risk_explanation(transactions: List[Transaction]) -> str:
        """Generate risk explanation"""
        total_amount = sum(t.amount for t in transactions)
        
        risk = (
            f"The identified transaction patterns pose significant risk for several reasons:\n\n"
            f"1. Financial Crime Risk: The total amount of ${total_amount:,.2f} involved in "
            f"suspicious activity represents substantial exposure to potential money laundering "
            f"or terrorist financing.\n\n"
            f"2. Regulatory Risk: The patterns observed are consistent with techniques used to "
            f"circumvent Bank Secrecy Act (BSA) and Anti-Money Laundering (AML) reporting "
            f"requirements.\n\n"
            f"3. Reputational Risk: Failure to identify and report such activity could result in "
            f"regulatory sanctions and damage to the institution's reputation.\n\n"
            f"4. Operational Risk: The sophistication of the activity suggests potential insider "
            f"knowledge or coordination that requires immediate investigation.\n\n"
            f"Based on these factors, the institution has determined that this activity warrants "
            f"filing a Suspicious Activity Report pursuant to applicable regulations."
        )
        
        return risk
    
    @staticmethod
    def generate_transaction_timeline(transactions: List[Transaction]) -> str:
        """Generate detailed transaction timeline"""
        if not transactions:
            return "No transactions to timeline."
        
        # Sort transactions by date
        sorted_txns = sorted(transactions, key=lambda x: x.transaction_date)
        
        timeline = "Detailed Transaction Timeline:\n\n"
        
        for i, txn in enumerate(sorted_txns, 1):
            timeline += (
                f"Transaction {i}:\n"
                f"  Date: {txn.transaction_date.strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"  Type: {txn.transaction_type.upper()}\n"
                f"  Amount: ${txn.amount:,.2f}\n"
                f"  Transaction ID: {txn.transaction_id}\n"
            )
            
            if txn.recipient_name:
                timeline += f"  Recipient: {txn.recipient_name}\n"
            if txn.recipient_account:
                timeline += f"  Recipient Account: {txn.recipient_account}\n"
            if txn.description:
                timeline += f"  Description: {txn.description}\n"
            
            timeline += "\n"
        
        return timeline.strip()
    
    @staticmethod
    def generate_full_narrative(
        summary: str,
        customer_behavior: str,
        suspicious_pattern: str,
        risk_explanation: str,
        transaction_timeline: str
    ) -> str:
        """Combine all sections into full narrative"""
        full_narrative = f"""
SUSPICIOUS ACTIVITY REPORT (SAR) NARRATIVE

{'-' * 80}
EXECUTIVE SUMMARY
{'-' * 80}

{summary}

{'-' * 80}
CUSTOMER BEHAVIOR ANALYSIS
{'-' * 80}

{customer_behavior}

{'-' * 80}
SUSPICIOUS PATTERNS IDENTIFIED
{'-' * 80}

{suspicious_pattern}

{'-' * 80}
RISK ASSESSMENT
{'-' * 80}

{risk_explanation}

{'-' * 80}
TRANSACTION TIMELINE
{'-' * 80}

{transaction_timeline}

{'-' * 80}
CONCLUSION
{'-' * 80}

Based on the analysis above, this activity has been deemed suspicious and warrants 
reporting to FinCEN and appropriate law enforcement authorities. The institution 
continues to monitor this account for additional suspicious activity.

Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        return full_narrative.strip()
    
    @staticmethod
    def generate_sar_narrative(
        db: Session,
        transactions: List[Transaction]
    ) -> SARNarrative:
        """
        Generate complete SAR narrative from transactions using AI
        Now includes reasoning trace for full audit trail
        """
        if not transactions:
            raise ValueError("No transactions provided for SAR generation")
        
        # Create SAR narrative first (to get ID for traces)
        sar = SARNarrative(
            account_id=transactions[0].account_id,
            customer_name=transactions[0].customer_name,
            summary="Generating...",  # Placeholder
            customer_behavior="",
            suspicious_pattern="",
            risk_explanation="",
            transaction_timeline="",
            full_narrative="",
            status="draft"
        )
        
        db.add(sar)
        db.flush()  # Get ID without committing
        
        # Generate all sections with LLM (and create reasoning traces)
        summary, _ = NarrativeService.generate_summary(transactions, db, sar.id)
        customer_behavior = NarrativeService.generate_customer_behavior(transactions)
        suspicious_pattern, _ = NarrativeService.generate_suspicious_pattern(transactions, db, sar.id)
        risk_explanation = NarrativeService.generate_risk_explanation(transactions)
        timeline = NarrativeService.generate_transaction_timeline(transactions)
        full_narrative = NarrativeService.generate_full_narrative(
            summary, customer_behavior, suspicious_pattern, 
            risk_explanation, timeline
        )
        
        # Update SAR with generated content
        sar.summary = summary
        sar.customer_behavior = customer_behavior
        sar.suspicious_pattern = suspicious_pattern
        sar.risk_explanation = risk_explanation
        sar.transaction_timeline = timeline
        sar.full_narrative = full_narrative
        
        db.commit()
        db.refresh(sar)
        
        return sar
