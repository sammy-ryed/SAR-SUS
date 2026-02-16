# LLM Integration Setup Guide

## Overview

The SAR Narrative Generator now includes **AI-powered narrative generation** with full **reasoning trace audit trail**. This fulfills the regulatory requirement that AI systems explain **why they wrote what they wrote**.

## Supported LLM Providers

### 1. OpenAI / OpenAI-Compatible APIs (Recommended)

**Use Cases:**
- Production deployments with OpenAI GPT models
- Local LLMs via LM Studio, Ollama, or llama.cpp servers

**Setup:**

```bash
# Install dependencies
pip install -r requirements.txt

# Configure .env
LLM_PROVIDER=openai
LLM_MODEL=gpt-3.5-turbo  # or gpt-4
OPENAI_API_KEY=sk-your-key-here
```

**For Local LLMs (Free):**

Using LM Studio or Ollama to run Llama 3.1, Mistral, etc:

```bash
# 1. Install LM Studio (https://lmstudio.ai)
# 2. Download Llama 3.1 or Mistral model
# 3. Start local server (usually http://localhost:1234)

# Configure .env
LLM_PROVIDER=openai
LLM_MODEL=llama-3.1-8b-instruct
OPENAI_API_BASE=http://localhost:1234/v1
OPENAI_API_KEY=not-needed  # Local doesn't need key
```

### 2. AWS Bedrock (Enterprise)

**Use Cases:**
- AWS cloud deployments
- Claude models (Anthropic)
- Enterprise compliance requirements

**Setup:**

```bash
# Uncomment in requirements.txt:
# boto3==1.34.69
# langchain-aws==0.1.0

pip install boto3 langchain-aws

# Configure AWS credentials
aws configure

# Configure .env
LLM_PROVIDER=bedrock
BEDROCK_MODEL_ID=anthropic.claude-v2
AWS_REGION=us-east-1
```

### 3. Local Models (Llama.cpp)

**Use Cases:**
- Complete air-gapped deployments
- Maximum privacy
- No API costs

**Setup:**

```bash
# Uncomment in requirements.txt:
# llama-cpp-python==0.2.56

pip install llama-cpp-python

# Download model (e.g., Llama 3.1 GGUF format)
# From https://huggingface.co/TheBloke

# Configure .env
LLM_PROVIDER=local
LOCAL_MODEL_PATH=/path/to/llama-3.1-8b-instruct.Q4_K_M.gguf
```

---

## Feature: Reasoning Trace (Audit Trail)

Every AI-generated SAR narrative now includes a **complete audit trail** showing:

1. **Input Data** - Which transactions were analyzed
2. **LLM Prompts** - Exact instructions sent to AI
3. **LLM Responses** - Raw AI outputs
4. **Data Sources** - Which database tables/fields influenced decisions
5. **Matched Typologies** - Money laundering patterns detected (structuring, layering, etc.)
6. **Confidence Scores** - AI certainty level
7. **Token Usage** - For cost tracking

### Database Schema

New table: `reasoning_traces`

```sql
CREATE TABLE reasoning_traces (
    id INT PRIMARY KEY,
    sar_id INT REFERENCES sar_narratives(id),
    reasoning_step VARCHAR(100),  -- "Pattern Detection", "Risk Assessment"
    step_order INT,
    input_data JSON,  -- Transactions analyzed
    data_sources JSON,  -- ["transactions", "detection_algorithms"]
    llm_provider VARCHAR(50),  -- "openai", "bedrock"
    llm_model VARCHAR(100),  -- "gpt-3.5-turbo"
    llm_prompt TEXT,  -- Full prompt sent
    llm_response TEXT,  -- Raw response
    llm_tokens_used INT,
    reasoning_explanation TEXT,  -- Human-readable
    confidence_score FLOAT,
    matched_typologies JSON,  -- ["Structuring", "Layering"]
    regulatory_citations JSON,  -- FinCEN references
    created_at TIMESTAMP
);
```

### API Endpoints

**Get Reasoning Traces for SAR:**
```bash
GET /api/reasoning/{sar_id}/traces
```

**Get Audit Summary:**
```bash
GET /api/reasoning/{sar_id}/audit-summary
```

Response:
```json
{
  "sar_id": 1,
  "trace_count": 2,
  "total_tokens": 1543,
  "data_sources": ["transactions", "detection_algorithms"],
  "typologies": ["Structuring", "High-Value Transactions"],
  "llm_models_used": ["gpt-3.5-turbo"],
  "steps": [
    {
      "step": "SAR Summary Generation",
      "order": 1,
      "explanation": "LLM analyzed 47 transactions totaling $500,000...",
      "confidence": 0.85,
      "model": "gpt-3.5-turbo"
    },
    {
      "step": "Suspicious Pattern Analysis",
      "order": 2,
      "explanation": "LLM matched patterns against FinCEN typologies...",
      "confidence": 0.90,
      "model": "gpt-3.5-turbo"
    }
  ]
}
```

**Get Detailed Trace (includes prompts):**
```bash
GET /api/reasoning/trace/{trace_id}?include_prompts=true
```

---

## How It Works

### Before (Template-Based):
```python
summary = f"This SAR concerns {account_id}..."  # Hardcoded template
```

### After (LLM-Powered):
```python
# 1. Prepare transaction data
data = {
    "account_id": "ACC123",
    "transaction_count": 47,
    "total_amount": 500000,
    "patterns": ["Velocity anomaly", "Structuring"]
}

# 2. LLM generates narrative
summary, trace = llm_service.generate_sar_summary(data)

# 3. Save reasoning trace to database
ReasoningTraceService.create_trace(db, sar_id, trace)
```

### Example LLM Prompt:
```
You are a financial compliance expert writing a Suspicious Activity Report (SAR).

Transaction Data:
- Account ID: ACC123
- Customer Name: John Doe
- Transaction Count: 47
- Total Amount: $500,000.00
- Date Range: January 1, 2026 to February 12, 2026
- Transaction Types: 40 transfer(s), 7 withdrawal(s)

Write a professional SAR summary paragraph that:
1. States the account and customer clearly
2. Describes the time period and transaction volume
3. Explains why this activity warrants investigation
4. Uses formal regulatory language

Summary:
```

### Example LLM Output:
```
This Suspicious Activity Report concerns account ACC123 belonging to John Doe. 
During the period of January 1, 2026 through February 12, 2026, the account 
exhibited 47 transactions totaling $500,000.00, consisting predominantly of 
transfers (40) and withdrawals (7). The high-velocity transaction pattern and 
systematic structuring of amounts to avoid reporting thresholds suggest possible 
layering activity consistent with money laundering typologies outlined in FinCEN 
guidance. This activity warrants immediate regulatory reporting and further 
investigation.
```

---

## Configuration Options

### LLM Temperature
Controls creativity vs consistency:
```bash
LLM_TEMPERATURE=0.3  # Low = consistent, formal language (recommended)
LLM_TEMPERATURE=0.7  # High = more creative (not recommended for compliance)
```

### Max Tokens
Controls response length:
```bash
LLM_MAX_TOKENS=2000  # ~1500 words
```

### Reasoning Trace
Enable/disable audit trail:
```bash
ENABLE_REASONING_TRACE=True  # Always True for production
SAVE_LLM_PROMPTS=True  # Save full prompts for regulation review
```

---

## Testing LLM Integration

### 1. Without LLM (Fallback Mode)
If LLM provider fails, system automatically falls back to templates:

```bash
# Don't set OPENAI_API_KEY
python main.py
# Still generates SARs using templates
```

### 2. With Local LLM (Free)
```bash
# Start LM Studio with Llama 3.1
# Set OPENAI_API_BASE=http://localhost:1234/v1
python main.py
# Generates AI-powered SARs locally
```

### 3. With OpenAI (Paid)
```bash
OPENAI_API_KEY=sk-...
LLM_MODEL=gpt-4  # Best quality
python main.py
```

---

## Cost Considerations

### OpenAI Pricing (Feb 2026):
- GPT-3.5-Turbo: ~$0.001 per 1K tokens
- GPT-4: ~$0.03 per 1K tokens

**Example SAR:**
- Input: ~500 tokens (transaction data)
- Output: ~800 tokens (narrative)
- Total: ~1300 tokens
- Cost with GPT-3.5: **$0.0013** per SAR
- Cost with GPT-4: **$0.04** per SAR

**At scale (10,000 SARs/year):**
- GPT-3.5: ~$13/year
- GPT-4: ~$400/year

### Free Options:
- Local LLMs (Llama 3.1, Mistral): **$0** (one-time download)
- LM Studio: **$0**
- Ollama: **$0**

---

## Regulatory Compliance

### Why Reasoning Trace Matters

Regulators (FinCEN, OCC, FDIC) **do not accept black-box AI**. You must prove:

1. **Transparency** - What data influenced decisions?
2. **Auditability** - Can you reproduce the output?
3. **Explainability** - Why did AI say X is suspicious?

### How This System Meets Requirements:

✅ **Complete Data Lineage** - `data_sources` field shows which tables/fields were used  
✅ **Reproducible** - Saved prompts allow re-running exact same inputs  
✅ **Explainable** - `reasoning_explanation` field provides human-readable justification  
✅ **Regulatory Citations** - `regulatory_citations` links to FinCEN guidance  
✅ **Typology Matching** - Shows which ML patterns were detected  
✅ **Confidence Scores** - Indicates AI certainty level  

### Audit Report Generation:

```bash
GET /api/reasoning/{sar_id}/audit-summary
```

Provides regulator-ready summary showing:
- Data sources consulted
- AI models used
- Decision-making steps
- Token usage (for validation)

---

## Next Steps

1. **Install Dependencies:**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Choose LLM Provider:**
   - For quick testing: Use templates (no LLM needed)
   - For free AI: Install LM Studio + Llama 3.1
   - For production: Set OPENAI_API_KEY

3. **Update Database:**
   ```bash
   python main.py
   # Creates reasoning_traces table automatically
   ```

4. **Generate Test SAR:**
   - Upload transactions via UI
   - Click "Generate SAR"
   - Check `/api/reasoning/1/audit-summary` for reasoning trace

5. **Review Audit Trail:**
   - Verify reasoning traces are saved
   - Check that prompts and responses are captured
   - Validate data lineage

---

## Troubleshooting

**"LLM generation failed. Falling back to template."**
- Check OPENAI_API_KEY or OPENAI_API_BASE
- Verify LM Studio server is running (if using local)
- Check network connectivity to OpenAI API

**"No reasoning traces found"**
- Ensure `ENABLE_REASONING_TRACE=True`
- Check database for `reasoning_traces` table
- Verify SAR was generated after LLM integration

**"Prompts not saved"**
- Set `SAVE_LLM_PROMPTS=True` in .env
- Restart backend server

---

## Architecture Diagram

```
┌─────────────────┐
│  Transactions   │
└────────┬────────┘
         │
         ▼
┌─────────────────────┐
│ Detection Service   │ ─────┐
│ (4 Algorithms)      │      │
└────────┬────────────┘      │
         │                    │
         ▼                    │ Input Data
┌─────────────────────┐      │
│  LLM Service        │◄─────┘
│  - OpenAI/Bedrock   │
│  - Local Models     │
└────────┬────────────┘
         │
         ├──────────────────┐
         │                  │
         ▼                  ▼
┌─────────────────┐  ┌──────────────────┐
│  SAR Narrative  │  │ Reasoning Trace  │
│  (Generated)    │  │ (Audit Trail)    │
└─────────────────┘  └──────────────────┘
```

---

## Summary

✅ **LLM Integration Complete**  
✅ **Reasoning Trace Implemented**  
✅ **3 LLM Providers Supported** (OpenAI, Bedrock, Local)  
✅ **Regulatory Compliant** (Explainable AI)  
✅ **Fallback to Templates** (Never breaks)  
✅ **API Endpoints for Audit** (`/reasoning/*`)  

**This fulfills the core requirement: "AI system that explains why it wrote what it wrote."**
