# Elaborate Indian Transaction Test Data - Summary

## Dataset Overview
- **Total Transactions**: 200
- **Currency**: INR (Indian Rupees)
- **Date Range**: February 1-13, 2026
- **Unique Accounts**: 48 customers
- **Total Transaction Value**: ₹1,057+ Crores

---

## Suspicious Patterns Designed for Detection

### 1. STRUCTURING (Breaking ₹10 Lakh Reporting Limit)

**High-Severity Cases:**

#### **Rajesh Kumar Sharma** (ACC_IN1001)
- Pattern: 7 deposits just below ₹10 lakh
- Amounts: ₹9.85L, ₹9.75L, ₹9.90L, ₹9.95L, ₹9.88L, ₹9.92L, ₹9.78L
- Total: ₹68.93 Lakh
- Red Flag: Classic structuring to avoid CTR filing

#### **Arjun Mehta** (ACC_IN1010)
- Pattern: 10 deposits in 75 minutes (9:00-11:15 AM)
- Amounts: All between ₹9.85L - ₹9.95L
- Total: ₹99.04 Lakh
- Red Flag: Rapid-fire structuring + high velocity

#### **Amit Gupta** (ACC_IN1014)
- Pattern: 10 deposits in 3 hours
- Amounts: ₹4.85L - ₹4.94L each
- Total: ₹48.98 Lakh
- Red Flag: Breaking down cash from shop "sales"

**Medium-Severity Cases:**

#### **Sanjay Deshmukh** (ACC_IN1003)
- Pattern: 8 deposits ~₹4.95L each over 2 days
- Total: ₹39.68 Lakh
- Description: Mixed payment methods (RTGS, NEFT, UPI, Cash, Cheque)

#### **Neha Agarwal** (ACC_IN1021)
- Pattern: 6 deposits ₹8.90L - ₹9.10L
- Total: ₹53.98 Lakh
- Description: Real estate commissions

#### **Ritu Kapoor** (ACC_IN1024)
- Pattern: 5 deposits ₹7.45L - ₹7.55L
- Total: ₹37.50 Lakh

---

### 2. HIGH-VELOCITY TRANSACTIONS

#### **Divya Srinivasan** (ACC_IN1019)
- Pattern: 10 ATM deposits in 2.5 hours (08:00-10:15)
- Amounts: ₹1.92L - ₹1.99L each
- Total: ₹19.57 Lakh
- Red Flag: Impossible cash deposit frequency

#### **Abhishek Roy** (ACC_IN1031)
- Pattern: 8 deposits in 2 hours (18:00-19:45)
- Amounts: ₹2.92L - ₹2.99L each
- Total: ₹23.64 Lakh
- Red Flag: Restaurant receipts every 15 minutes

#### **Mohammed Akhtar Khan** (ACC_IN1008)
- Pattern: 8 deposits over 2 days
- Amounts: ₹2.45L - ₹2.55L each
- Total: ₹19.98 Lakh

#### **Rahul Chopra** (ACC_IN1012)
- Pattern: 10 UPI collections in 4.5 hours
- Amounts: ₹1.45L - ₹1.55L each
- Total: ₹14.98 Lakh

---

### 3. HIGH-RISK OFFSHORE TRANSFERS

#### **Kavita Nair** (ACC_IN1013) → Switzerland
- 2 transfers to Zurich Capital AG
- Amounts: ₹7.5 Cr + ₹6.8 Cr = ₹14.3 Crores
- Red Flag: Swiss account, tax haven

#### **Gauri Kulkarni** (ACC_IN1030) → Luxembourg
- 2 transfers to Luxembourg Holding SA
- Amounts: ₹15.5 Cr + ₹14.8 Cr = ₹30.3 Crores
- Red Flag: Luxembourg holding company

#### **Tanvi Bhattacharya** (ACC_IN1035) → Mauritius
- 2 transfers to Mauritius Offshore Fund
- Description: "Tax planning", "Asset protection"
- Amounts: ₹8.9 Cr + ₹8.5 Cr = ₹17.4 Crores

#### **Rajiv Sinha** (ACC_IN1045) → Seychelles
- 2 transfers to Seychelles Trading Co
- Amounts: ₹9.5 Cr + ₹9.2 Cr = ₹18.7 Crores

#### **Nisha Menon** (ACC_IN1037) → Cayman Islands
- 2 transfers to Cayman Islands Trust
- Description: "Estate planning", "Wealth preservation"
- Amounts: ₹6.5 Cr + ₹6.2 Cr = ₹12.7 Crores

#### **Manish Sharma** (ACC_IN1025) → British Virgin Islands
- 2 transfers to BVI Holdings Corp
- Amounts: ₹5.8 Cr + ₹5.5 Cr = ₹11.3 Crores

#### **Suresh Krishnan** (ACC_IN1018) → Panama
- 2 transfers to Panama Offshore Corp
- Amounts: ₹4.5 Cr + ₹4.2 Cr = ₹8.7 Crores

#### **Priya Patel** (ACC_IN1002) → UAE
- 3 transfers to Zayed Trading LLC
- Amounts: ₹2.5 Cr, ₹3.2 Cr, ₹2.8 Cr = ₹8.5 Crores
- Description: Export payments (possible hawala)

#### **Siddharth Bose** (ACC_IN1040) → Dubai
- 3 transfers for Dubai Gold Trading LLC
- Amounts: ₹4.5 Cr, ₹4.2 Cr, ₹4.35 Cr = ₹13.05 Crores
- Red Flag: Bullion/gold trade (common for black money conversion)

---

### 4. ROUND-TRIPPING (Circular Money Flow)

#### **Vikram Singh Rathore Circuit** (₹8.5 Crores)
```
ACC_IN1005 (Vikram) 
  ↓ ₹8.5 Cr (Gift to spouse)
ACC_IN1006 (Meera Singh Rathore)
  ↓ ₹8.5 Cr (Business investment)
ACC_IN1007 (Vikram Enterprises Pvt Ltd)
  ↓ ₹8.49 Cr (Director loan repayment)
ACC_IN1005 (Vikram) ← Back to start!
```
- Pattern: Money circles back in 1 hour
- Red Flag: Layering to create legitimate appearance

#### **Aditya Saxena Circuit** (₹25 Crores)
```
ACC_IN1022 (Aditya)
  ↓ ₹24.95 Cr (Trust transfer)
ACC_IN1023 (Saxena Family Trust)
  ↓ ₹24.9 Cr (Loan to beneficiary)
ACC_IN1022 (Aditya) ← Back!
```
- Pattern: Inheritance → Trust → Loan back
- Red Flag: Tax avoidance scheme

#### **Simran Kaur Circuit** (₹10 Crores)
```
ACC_IN1032 (Simran - Lottery winnings)
  ↓ ₹10 Cr (Investment company)
ACC_IN1033 (Kaur Investments Pvt)
  ↓ ₹9.95 Cr (Dividend payment)
ACC_IN1032 (Simran) ← Back!
```
- Red Flag: Lottery winnings round-tripped

#### **Vishal Mishra Circuit** (₹28 Crores)
```
ACC_IN1042 (Vishal - IPO allotment)
  ↓ ₹28 Cr (HUF contribution)
ACC_IN1043 (Mishra HUF)
  ↓ ₹27.95 Cr (HUF distribution)
ACC_IN1042 (Vishal) ← Back!
```
- Red Flag: HUF abuse for tax evasion

#### **Ashok Tiwari Circuit** (₹20 Crores)
```
ACC_IN1047 (Ashok - Land sale)
  ↓ ₹20 Cr (Partnership investment)
ACC_IN1048 (Tiwari Brothers Pvt)
  ↓ ₹19.95 Cr (Loan repayment)
ACC_IN1047 (Ashok) ← Back!
```

---

### 5. LARGE CASH WITHDRAWALS (Possible Black Money)

#### **Ishita Das** (ACC_IN1039)
- Deposit: ₹50 Crores (Business merger)
- Withdrawals: ₹25 Cr + ₹24.95 Cr = ₹49.95 Crores
- Red Flag: Converting to untraceable cash

#### **Aditya Saxena** (ACC_IN1022)
- Deposit: ₹25 Crores (Inheritance)
- Immediate round-tripping (see circuit above)

#### **Karan Malhotra** (ACC_IN1016)
- Deposit: ₹12.5 Crores (Business sale)
- Withdrawal: ₹12.45 Crores (within 30 minutes!)
- Red Flag: Immediate cash conversion

#### **Varun Dhawan** (ACC_IN1027)
- Deposit: ₹18.5 Crores (Property sale)
- Withdrawals: ₹9.2 Cr + ₹9.25 Cr = ₹18.45 Crores
- Red Flag: Same-day cash withdrawals

---

### 6. SMURFING (Multiple Small Deposits)

Many accounts show smurfing patterns where amounts are deliberately varied to avoid detection:

- **Praveen Nambiar** (ACC_IN1036): 7 deposits ₹1.92L-₹1.98L
- **Anjali Verma** (ACC_IN1026): 8 deposits ₹3.92L-₹3.99L (Tuition fees)
- **Meera Raghavan** (ACC_IN1041): 8 deposits ₹1.42L-₹1.49L (Software fees)
- **Preeti Choudhary** (ACC_IN1044): 5 deposits ₹7.92L-₹7.98L (Salon)

---

## How to Test

### Step 1: Upload the Data
```bash
cd D:\SAR\backend
.\venv\Scripts\activate
python upload_indian_data.py
```

### Step 2: Run Detection
```bash
# API call
curl -X POST http://localhost:8000/api/detect/suspicious
```

### Step 3: Review Alerts
```bash
# Check generated alerts
curl http://localhost:8000/api/alerts/list

# Get statistics
curl http://localhost:8000/api/alerts/statistics
```

### Step 4: Generate SAR
Pick a suspicious account and generate SAR narrative:
```bash
# Example: Generate SAR for Rajesh Kumar Sharma (Structuring)
curl -X POST http://localhost:8000/api/sar/generate \
  -H "Content-Type: application/json" \
  -d '{"account_id": "ACC_IN1001"}'
```

### Step 5: Check Reasoning Trace
```bash
# Get the SAR ID from step 4, then:
curl http://localhost:8000/api/reasoning/traces/{sar_id}
```

---

## Expected Detection Results

**Structuring Cases**: 15-20 accounts
**High-Velocity**: 8-10 accounts  
**High-Value Transactions**: 20+ accounts (>₹10L)
**High-Risk Recipients**: 12 offshore accounts
**Total Alerts Expected**: 50-70 alerts

---

## Suspicious Typologies Covered

✅ Structuring (Cash Transaction Report avoidance)
✅ Smurfing (Multiple small deposits)
✅ High-velocity transactions  
✅ Offshore transfers to tax havens
✅ Round-tripping / Layering
✅ Large cash withdrawals
✅ Trade-based money laundering (Gold, Export/Import)
✅ Real estate proceeds
✅ Shell company transactions
✅ HUF (Hindu Undivided Family) abuse

---

## Regulatory Compliance Notes

This dataset tests compliance with:
- **PMLA (Prevention of Money Laundering Act)**
- **CTR (Cash Transaction Report) - ₹10 Lakh threshold**
- **STR (Suspicious Transaction Report) requirements**
- **FATF Guidelines** on high-risk jurisdictions
- **RBI Master Directions** on KYC/AML

---

## Real-World Scenarios Simulated

1. **Jewellery Business**: Arjun Mehta (classic structuring)
2. **Real Estate**: Multiple agents with commission patterns
3. **Import/Export**: UAE, Dubai, Singapore connections
4. **Shell Companies**: BVI, Panama, Cyprus, Seychelles
5. **Education/Service**: Coaching centers, gyms, salons
6. **Construction**: Ashok Tiwari (land deals)
7. **Pharmaceutical**: Rohit Bhatt (cash-intensive)
8. **Restaurant**: Abhishek Roy (daily cash deposits)

---

**Created**: Feb 12, 2026  
**Currency**: Indian Rupees (INR)  
**Compliance Framework**: RBI/PMLA/FATF
