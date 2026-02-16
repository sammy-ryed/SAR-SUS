"""
RAG Service - Retrieval-Augmented Generation for SAR narratives
Uses ChromaDB to retrieve similar cases and regulatory guidance
"""
import os
import json
from typing import List, Dict, Optional
from pathlib import Path

try:
    import chromadb
    from chromadb.config import Settings
    from sentence_transformers import SentenceTransformer
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    print("Warning: ChromaDB not available. RAG features disabled.")

from ..core.config import settings


class RAGService:
    """Service for Retrieval-Augmented Generation using ChromaDB"""
    
    def __init__(self):
        self.enabled = settings.ENABLE_RAG and CHROMADB_AVAILABLE
        self.client = None
        self.collection = None
        self.embedding_model = None
        
        if self.enabled:
            self._initialize_chromadb()
    
    def _initialize_chromadb(self):
        """Initialize ChromaDB client and collection"""
        try:
            # Create data directory if it doesn't exist
            db_path = Path(settings.VECTOR_DB_PATH)
            db_path.mkdir(parents=True, exist_ok=True)
            
            # Initialize ChromaDB client
            self.client = chromadb.PersistentClient(
                path=str(db_path),
                settings=Settings(anonymized_telemetry=False)
            )
            
            # Get or create collection for SAR templates and guidelines
            self.collection = self.client.get_or_create_collection(
                name="sar_knowledge_base",
                metadata={"description": "SAR templates, regulatory guidelines, and past cases"}
            )
            
            # Initialize embedding model
            self.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
            
            print(f"✅ RAG Service initialized with {self.collection.count()} documents")
            
            # Auto-populate if empty
            if self.collection.count() == 0:
                self._populate_initial_knowledge()
        
        except Exception as e:
            print(f"❌ RAG Service initialization failed: {e}")
            self.enabled = False
    
    def _populate_initial_knowledge(self):
        """Populate with initial regulatory guidance and templates"""
        
        knowledge_base = [
            {
                "id": "fincen_structuring_guidance",
                "type": "regulatory_guidance",
                "source": "FinCEN",
                "content": """
Structuring (also known as smurfing) involves breaking up large transactions into smaller 
amounts to avoid reporting thresholds. The Bank Secrecy Act requires financial institutions 
to report cash transactions over $10,000. Structuring transactions to evade this requirement 
is illegal under 31 U.S.C. § 5324.

Key indicators of structuring:
- Multiple transactions just below $10,000 threshold
- Transactions occurring in rapid succession
- Similar transaction amounts across multiple accounts
- Customer requests specific amounts to avoid reporting
- Pattern of cash deposits followed by wire transfers

SAR filing is mandatory when structuring is suspected, regardless of transaction amount.
                """,
                "metadata": {
                    "regulation": "31 U.S.C. § 5324",
                    "typology": "Structuring"
                }
            },
            {
                "id": "fincen_velocity_guidance",
                "type": "regulatory_guidance",
                "source": "FinCEN",
                "content": """
High-velocity transaction patterns can indicate money laundering, particularly in the 
layering stage. Rapid movement of funds through accounts is used to obscure the origin 
of illicit funds.

Red flags for velocity-based suspicious activity:
- Unusually high number of transactions in short time period
- Funds deposited and immediately withdrawn or transferred
- Accounts with minimal balance but high transaction volume
- Cross-account transfers with no apparent business purpose
- Round-dollar amounts in rapid succession

Financial institutions must analyze transaction velocity relative to the customer's 
normal banking behavior and business profile.
                """,
                "metadata": {
                    "typology": "Layering",
                    "red_flag": "High Velocity"
                }
            },
            {
                "id": "fincen_high_risk_jurisdiction",
                "type": "regulatory_guidance",
                "source": "FinCEN",
                "content": """
Transfers to or from high-risk jurisdictions require enhanced scrutiny. High-risk 
jurisdictions include those identified by FATF (Financial Action Task Force) as having 
weak AML/CFT controls, countries under sanctions, or regions known for illicit finance.

Enhanced due diligence is required for:
- Wire transfers to offshore banking centers
- Transactions involving shell companies in tax havens
- Transfers to countries with bank secrecy laws
- Payments to regions with high terrorist financing risk

Financial institutions must maintain updated lists of high-risk jurisdictions and 
apply appropriate controls. Suspicious activity should be reported even when transactions 
comply with OFAC regulations.
                """,
                "metadata": {
                    "typology": "International Money Laundering",
                    "compliance": "FATF Guidance"
                }
            },
            {
                "id": "sar_narrative_template_1",
                "type": "sar_template",
                "source": "Best Practice",
                "content": """
EXAMPLE SAR NARRATIVE - Structuring Case:

This Suspicious Activity Report concerns Account [ACCOUNT] held by [CUSTOMER NAME]. 
Between [START DATE] and [END DATE], the account exhibited systematic structuring 
behavior inconsistent with legitimate banking activity.

Suspicious Pattern:
The customer conducted [X] cash deposits over [Y] days, each ranging from $[AMT1] to 
$[AMT2], deliberately structured to avoid the $10,000 Currency Transaction Report threshold. 
The deposits occurred at multiple branch locations and ATMs, demonstrating knowledge of 
reporting requirements. Total structured deposits: $[TOTAL].

Customer Explanation:
When questioned, the customer provided vague explanations regarding the source of funds, 
citing "business receipts" without supporting documentation. The stated business activity 
is inconsistent with the volume and pattern of cash deposits observed.

Conclusion:
Based on 31 U.S.C. § 5324 and FinCEN guidance, this activity constitutes suspected 
structuring to evade reporting requirements. The institution has filed this SAR and 
continues to monitor the account for additional suspicious activity.
                """,
                "metadata": {
                    "template_type": "Structuring",
                    "completeness": "High"
                }
            },
            {
                "id": "sar_narrative_template_2",
                "type": "sar_template",
                "source": "Best Practice",
                "content": """
EXAMPLE SAR NARRATIVE - Layering/Velocity Case:

This report addresses suspicious high-velocity transaction activity in Account [ACCOUNT] 
belonging to [CUSTOMER NAME]. During the period [START DATE] to [END DATE], the account 
demonstrated layering patterns consistent with money laundering typologies.

Transaction Pattern:
The account received [X] wire transfers totaling $[TOTAL] from multiple domestic and 
international sources. Within 24-48 hours of each deposit, funds were rapidly transferred 
to third parties or withdrawn in cash. The account maintained a minimal balance despite 
$[TOTAL] in throughput, indicating a pass-through account.

Risk Indicators:
- Velocity: [X] transactions in [Y] hours
- Layering: Funds moved through [Z] intermediary accounts
- High-risk jurisdictions: Transfers to/from [COUNTRIES]
- No apparent legitimate business purpose

Due Diligence:
Enhanced due diligence revealed inconsistencies between the customer's stated occupation 
([OCCUPATION]) and transaction behavior. The customer could not provide satisfactory 
explanation for the source or destination of funds.

Conclusion:
This activity exhibits characteristics of layering in a money laundering scheme. 
The institution has suspended account activity pending investigation and files this 
SAR pursuant to BSA/AML requirements.
                """,
                "metadata": {
                    "template_type": "Layering/Velocity",
                    "completeness": "High"
                }
            },
            {
                "id": "bsa_aml_compliance",
                "type": "regulatory_guidance",
                "source": "BSA/AML",
                "content": """
The Bank Secrecy Act (BSA) requires financial institutions to assist government agencies 
in detecting and preventing money laundering. Key requirements include:

1. Customer Identification Program (CIP): Verify customer identity
2. Customer Due Diligence (CDD): Understand nature and purpose of customer relationships
3. Enhanced Due Diligence (EDD): Additional scrutiny for high-risk customers
4. Suspicious Activity Reporting: File SARs within 30 days of detection
5. Currency Transaction Reporting: Report cash transactions over $10,000

SAR Narrative Requirements:
- Clear chronological description of suspicious activity
- Specific transaction details (dates, amounts, parties)
- Explanation of why activity is suspicious
- Customer's explanation (if obtained)
- Link to money laundering typologies

SARs must be filed within 30 days of initial detection. Institutions must maintain 
SAR confidentiality and cannot disclose SAR filing to customers.
                """,
                "metadata": {
                    "regulation": "Bank Secrecy Act",
                    "compliance_deadline": "30 days"
                }
            }
        ]
        
        # Ingest into ChromaDB
        try:
            ids = [doc["id"] for doc in knowledge_base]
            documents = [doc["content"] for doc in knowledge_base]
            metadatas = [
                {
                    "type": doc["type"],
                    "source": doc["source"],
                    **doc.get("metadata", {})
                }
                for doc in knowledge_base
            ]
            
            self.collection.add(
                ids=ids,
                documents=documents,
                metadatas=metadatas
            )
            
            print(f"✅ Populated knowledge base with {len(knowledge_base)} documents")
        
        except Exception as e:
            print(f"❌ Failed to populate knowledge base: {e}")
    
    def retrieve_relevant_context(
        self,
        query: str,
        top_k: int = None,
        filter_type: Optional[str] = None
    ) -> List[Dict]:
        """
        Retrieve relevant documents from knowledge base
        
        Args:
            query: Search query (transaction description, pattern, etc.)
            top_k: Number of results to return (default from settings)
            filter_type: Filter by document type (e.g., "regulatory_guidance", "sar_template")
        
        Returns:
            List of relevant documents with content and metadata
        """
        if not self.enabled:
            return []
        
        if top_k is None:
            top_k = settings.RAG_TOP_K
        
        try:
            # Build filter if specified
            where_filter = {"type": filter_type} if filter_type else None
            
            # Query ChromaDB
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k,
                where=where_filter
            )
            
            # Format results
            retrieved_docs = []
            if results and results["documents"]:
                for i in range(len(results["documents"][0])):
                    retrieved_docs.append({
                        "content": results["documents"][0][i],
                        "metadata": results["metadatas"][0][i],
                        "distance": results["distances"][0][i] if "distances" in results else None
                    })
            
            return retrieved_docs
        
        except Exception as e:
            print(f"❌ RAG retrieval failed: {e}")
            return []
    
    def enhance_prompt_with_context(
        self,
        base_prompt: str,
        query: str,
        filter_type: Optional[str] = None
    ) -> str:
        """
        Enhance LLM prompt with retrieved regulatory context
        
        Args:
            base_prompt: Original prompt template
            query: Description of the case for retrieval
            filter_type: Filter retrieved documents by type
        
        Returns:
            Enhanced prompt with regulatory context
        """
        if not self.enabled:
            return base_prompt
        
        # Retrieve relevant context
        context_docs = self.retrieve_relevant_context(query, filter_type=filter_type)
        
        if not context_docs:
            return base_prompt
        
        # Build context section
        context_section = "\n\nRELEVANT REGULATORY GUIDANCE AND TEMPLATES:\n\n"
        
        for i, doc in enumerate(context_docs, 1):
            source = doc["metadata"].get("source", "Unknown")
            doc_type = doc["metadata"].get("type", "document")
            context_section += f"{i}. [{source} - {doc_type}]\n{doc['content']}\n\n"
        
        context_section += "Use the above guidance to inform your SAR narrative. Cite relevant regulations and typologies.\n\n"
        
        # Insert context before the main prompt
        enhanced_prompt = context_section + base_prompt
        
        return enhanced_prompt
    
    def add_approved_sar(
        self,
        sar_id: int,
        narrative: str,
        metadata: Dict
    ):
        """
        Add an approved SAR to the knowledge base for future reference
        
        Args:
            sar_id: SAR narrative ID
            narrative: Full SAR narrative text
            metadata: Additional metadata (account, patterns, etc.)
        """
        if not self.enabled:
            return
        
        try:
            doc_id = f"approved_sar_{sar_id}"
            
            self.collection.add(
                ids=[doc_id],
                documents=[narrative],
                metadatas=[{
                    "type": "approved_sar",
                    "sar_id": str(sar_id),
                    **metadata
                }]
            )
            
            print(f"✅ Added approved SAR {sar_id} to knowledge base")
        
        except Exception as e:
            print(f"❌ Failed to add SAR to knowledge base: {e}")


# Singleton instance
rag_service = RAGService()
