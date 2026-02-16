"""
LLM Service - Interface for AI narrative generation
Supports multiple LLM providers: OpenAI, AWS Bedrock, Local models
"""
import json
from typing import Dict, List, Optional, Tuple
try:
    import tiktoken
except ImportError:
    tiktoken = None

from ..core.config import settings
from .rag_service import rag_service


class LLMService:
    """Service for interacting with Large Language Models"""
    
    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        self.model_name = settings.LLM_MODEL
        self.temperature = settings.LLM_TEMPERATURE
        self.max_tokens = settings.LLM_MAX_TOKENS
        self.llm = self._initialize_llm()
    
    def _initialize_llm(self):
        """Initialize LLM based on configured provider"""
        if self.provider == "openai":
            return self._init_openai()
        elif self.provider == "bedrock":
            return self._init_bedrock()
        elif self.provider == "local":
            return self._init_local()
        else:
            # Fallback to template-based for now
            return None
    
    def _init_openai(self):
        """Initialize OpenAI LLM (or OpenAI-compatible API)"""
        try:
            from langchain_community.chat_models import ChatOpenAI
            
            kwargs = {
                "model_name": self.model_name,
                "temperature": self.temperature,
                "max_tokens": self.max_tokens,
            }
            
            if settings.OPENAI_API_KEY:
                kwargs["openai_api_key"] = settings.OPENAI_API_KEY
            
            if settings.OPENAI_API_BASE:
                kwargs["openai_api_base"] = settings.OPENAI_API_BASE
            
            return ChatOpenAI(**kwargs)
        except Exception as e:
            print(f"Warning: Failed to initialize OpenAI LLM: {e}")
            return None
    
    def _init_bedrock(self):
        """Initialize AWS Bedrock LLM"""
        try:
            from langchain_community.llms import Bedrock
            
            return Bedrock(
                model_id=settings.BEDROCK_MODEL_ID,
                region_name=settings.AWS_REGION,
                model_kwargs={
                    "temperature": self.temperature,
                    "max_tokens_to_sample": self.max_tokens
                }
            )
        except Exception as e:
            print(f"Warning: Failed to initialize Bedrock LLM: {e}")
            return None
    
    def _init_local(self):
        """Initialize local LLM (Llama, Mistral)"""
        try:
            from langchain_community.llms import LlamaCpp
            
            if not settings.LOCAL_MODEL_PATH:
                raise ValueError("LOCAL_MODEL_PATH not configured")
            
            return LlamaCpp(
                model_path=settings.LOCAL_MODEL_PATH,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                n_ctx=4096,  # Context window
                verbose=False
            )
        except Exception as e:
            print(f"Warning: Failed to initialize local LLM: {e}")
            return None
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in text (for audit trail)"""
        if tiktoken is None:
            # Rough estimate: ~4 chars per token
            return len(text) // 4
        
        try:
            encoding = tiktoken.encoding_for_model(self.model_name)
            return len(encoding.encode(text))
        except:
            return len(text) // 4
    
    def generate_sar_summary(
        self, 
        transactions_data: Dict,
        enable_trace: bool = True
    ) -> Tuple[str, Optional[Dict]]:
        """
        Generate SAR summary using LLM
        
        Returns: (generated_text, reasoning_trace_data)
        """
        prompt_template = """You are a financial compliance expert writing a Suspicious Activity Report (SAR).

IMPORTANT INSTRUCTIONS:
- Be completely unbiased and objective in your analysis
- Do NOT discriminate based on customer name, nationality, race, religion, or gender
- Focus ONLY on transaction patterns and financial behaviors
- Use formal, professional regulatory language
- Stay strictly on-topic (financial crime detection only)
- Base conclusions solely on factual transaction data

Transaction Data:
- Account ID: {account_id}
- Customer Name: {customer_name}
- Transaction Count: {transaction_count}
- Total Amount: ${total_amount:,.2f}
- Date Range: {start_date} to {end_date}
- Transaction Types: {transaction_types}

Write a professional SAR summary paragraph that:
1. States the account and customer clearly
2. Describes the time period and transaction volume
3. Explains why this activity warrants investigation
4. Uses formal regulatory language
5. Avoids any biased or discriminatory language

Summary:"""
        
        # Enhance with RAG context if enabled
        if settings.ENABLE_RAG:
            query_for_rag = f"Suspicious transactions: {transactions_data['transaction_count']} transactions totaling ${transactions_data['total_amount']:,.2f}"
            prompt = rag_service.enhance_prompt_with_context(
                prompt_template,
                query_for_rag,
                filter_type="regulatory_guidance"
            )
            prompt = prompt.format(**transactions_data)
        else:
            prompt = prompt_template.format(**transactions_data)
        
        if self.llm is None:
            # Fallback to template-based generation
            return self._template_summary(transactions_data), None
        
        try:
            # Generate with LLM
            response = self.llm.invoke(prompt)
            
            # Extract text from response
            if isinstance(response, str):
                generated_text = response
            elif hasattr(response, 'content'):
                generated_text = response.content
            else:
                generated_text = str(response)
            
            # Create reasoning trace
            trace_data = None
            if enable_trace and settings.ENABLE_REASONING_TRACE:
                trace_data = {
                    "reasoning_step": "SAR Summary Generation",
                    "step_order": 1,
                    "input_data": transactions_data,
                    "data_sources": ["transactions"],
                    "llm_provider": self.provider,
                    "llm_model": self.model_name,
                    "llm_prompt": prompt if settings.SAVE_LLM_PROMPTS else None,
                    "llm_response": generated_text,
                    "llm_tokens_used": self.count_tokens(prompt + generated_text),
                    "reasoning_explanation": (
                        f"LLM analyzed {transactions_data['transaction_count']} transactions "
                        f"totaling ${transactions_data['total_amount']:,.2f} and generated "
                        f"a summary highlighting suspicious patterns."
                    ),
                    "confidence_score": 0.85
                }
            
            return generated_text.strip(), trace_data
        
        except Exception as e:
            print(f"LLM generation failed: {e}. Falling back to template.")
            return self._template_summary(transactions_data), None
    
    def _template_summary(self, data: Dict) -> str:
        """Fallback template-based summary"""
        return (
            f"This Suspicious Activity Report (SAR) concerns suspicious banking activity "
            f"observed in account {data['account_id']} belonging to "
            f"{data['customer_name']}. Between {data['start_date']} "
            f"and {data['end_date']}, a total of {data['transaction_count']} "
            f"transaction(s) were identified with a cumulative value of ${data['total_amount']:,.2f}. "
            f"These transactions exhibit patterns that warrant further investigation and "
            f"reporting to appropriate authorities."
        )
    
    def generate_suspicious_pattern(
        self,
        pattern_data: Dict,
        enable_trace: bool = True
    ) -> Tuple[str, Optional[Dict]]:
        """Generate suspicious pattern analysis using LLM"""
        
        prompt_template = """You are a financial crimes investigator analyzing suspicious transaction patterns.

CRITICAL COMPLIANCE REQUIREMENTS:
- Remain completely unbiased and objective
- Do NOT make assumptions based on customer demographics
- Focus exclusively on transaction behaviors and patterns
- Cite specific FinCEN guidance and BSA/AML regulations
- Stay strictly on-topic (financial crime analysis only)
- Use evidence-based reasoning

Detected Patterns:
{patterns}

Transaction Details:
- Total Transactions: {transaction_count}
- Total Amount: ${total_amount:,.2f}
- Accounts Involved: {accounts}

Based on FinCEN guidance and BSA/AML regulations, explain:
1. What specific suspicious patterns are present
2. Which money laundering typologies these match (structuring, layering, etc.)
3. Why these patterns indicate potential illicit activity
4. Regulatory reporting thresholds involved

Use professional, regulatory-compliant language. Be specific about the patterns observed.

Analysis:"""
        
        # Enhance with RAG context if enabled
        if settings.ENABLE_RAG:
            query_for_rag = f"Suspicious patterns: {pattern_data['patterns']}"
            prompt = rag_service.enhance_prompt_with_context(
                prompt_template,
                query_for_rag,
                filter_type=None  # Get both templates and guidance
            )
            prompt = prompt.format(**pattern_data)
        else:
            prompt = prompt_template.format(**pattern_data)
        
        if self.llm is None:
            return self._template_pattern(pattern_data), None
        
        try:
            response = self.llm.invoke(prompt)
            
            if isinstance(response, str):
                generated_text = response
            elif hasattr(response, 'content'):
                generated_text = response.content
            else:
                generated_text = str(response)
            
            trace_data = None
            if enable_trace and settings.ENABLE_REASONING_TRACE:
                trace_data = {
                    "reasoning_step": "Suspicious Pattern Analysis",
                    "step_order": 2,
                    "input_data": pattern_data,
                    "data_sources": ["transactions", "detection_algorithms"],
                    "llm_provider": self.provider,
                    "llm_model": self.model_name,
                    "llm_prompt": prompt if settings.SAVE_LLM_PROMPTS else None,
                    "llm_response": generated_text,
                    "llm_tokens_used": self.count_tokens(prompt + generated_text),
                    "reasoning_explanation": (
                        f"LLM analyzed detected patterns and matched them against "
                        f"known money laundering typologies (FinCEN guidance)."
                    ),
                    "matched_typologies": self._extract_typologies(generated_text),
                    "confidence_score": 0.90
                }
            
            return generated_text.strip(), trace_data
        
        except Exception as e:
            print(f"LLM generation failed: {e}. Falling back to template.")
            return self._template_pattern(pattern_data), None
    
    def _template_pattern(self, data: Dict) -> str:
        """Fallback template-based pattern analysis"""
        return f"The following suspicious patterns were identified:\n\n{data['patterns']}"
    
    def _extract_typologies(self, text: str) -> List[str]:
        """Extract money laundering typologies mentioned in text"""
        typologies = []
        keywords = [
            "structuring", "smurfing", "layering", "placement", "integration",
            "trade-based laundering", "cash intensive", "shell company",
            "wire fraud", "check kiting"
        ]
        
        text_lower = text.lower()
        for keyword in keywords:
            if keyword in text_lower:
                typologies.append(keyword.title())
        
        return typologies


# Singleton instance
llm_service = LLMService()
