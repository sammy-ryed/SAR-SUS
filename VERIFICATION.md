# Setup Verification Checklist

Use this checklist to verify your SAR application is set up correctly.

## ✅ Prerequisites

- [ ] Python 3.9+ installed
  ```powershell
  python --version
  ```

- [ ] Node.js 18+ installed
  ```powershell
  node --version
  ```

- [ ] PostgreSQL installed and running
  ```powershell
  # Check if service is running (Windows)
  Get-Service -Name postgresql*
  ```

- [ ] Git installed (optional)
  ```powershell
  git --version
  ```

## ✅ Database Setup

- [ ] PostgreSQL is running
- [ ] Database `sar_db` created
  ```sql
  \l  -- List databases in psql
  ```

- [ ] Can connect to database
  ```powershell
  cd backend
  python scripts/test_connection.py
  ```
  Expected output: `✅ Database connection successful!`

- [ ] Database tables created
  ```powershell
  python scripts/init_db.py
  ```
  Expected output: `✅ Database initialized successfully!`

## ✅ Backend Setup

- [ ] Virtual environment created
  ```powershell
  cd backend
  # Check if venv folder exists
  Test-Path venv
  ```

- [ ] Virtual environment activated
  ```powershell
  # You should see (venv) in your prompt
  ```

- [ ] Dependencies installed
  ```powershell
  pip list
  # Should show fastapi, sqlalchemy, etc.
  ```

- [ ] `.env` file exists and configured
  ```powershell
  Test-Path .env
  # Check DATABASE_URL is correct
  ```

- [ ] Backend starts without errors
  ```powershell
  python main.py
  ```
  Expected output: 
  ```
  Initializing database...
  Database initialized successfully
  INFO:     Application startup complete.
  INFO:     Uvicorn running on http://0.0.0.0:8000
  ```

- [ ] API documentation accessible
  - Open browser: http://localhost:8000/docs
  - Should see Swagger UI with all endpoints

- [ ] Health check works
  - Visit: http://localhost:8000/health
  - Should return: `{"status": "healthy", "service": "SAR Narrative Generator"}`

## ✅ Frontend Setup

- [ ] Dependencies installed
  ```powershell
  cd frontend
  # Check if node_modules exists
  Test-Path node_modules
  ```

- [ ] `.env.local` file exists
  ```powershell
  Test-Path .env.local
  ```

- [ ] Frontend starts without errors
  ```powershell
  npm run dev
  ```
  Expected output:
  ```
  ▲ Next.js 14.x.x
  - Local:        http://localhost:3000
  ✓ Ready in Xs
  ```

- [ ] Frontend accessible
  - Open browser: http://localhost:3000
  - Should see "SAR Narrative Generator" dashboard

## ✅ Functional Tests

### Test 1: File Upload
- [ ] Upload button is visible on dashboard
- [ ] Can select CSV file from `sample_data/transactions.csv`
- [ ] Upload completes successfully
- [ ] Success message shows count of uploaded transactions
- [ ] Transactions appear in the table below

### Test 2: Transaction Display
- [ ] Transaction table shows uploaded data
- [ ] Can see transaction details (ID, customer, date, amount)
- [ ] Pagination works (if more than 20 transactions)
- [ ] Filter buttons work (All/Suspicious/Normal)

### Test 3: Suspicious Detection
- [ ] "Run Detection" button visible in Detection Panel
- [ ] Click "Run Detection"
- [ ] Detection completes (might take a few seconds)
- [ ] Suspicious activity groups appear
- [ ] Groups show pattern type, customer, and amount
- [ ] "Generate SAR" button visible on each group

### Test 4: SAR Generation
- [ ] Click "Generate SAR" on a suspicious group
- [ ] Redirected to SAR editor page
- [ ] All narrative sections populated:
  - Executive Summary
  - Customer Behavior Analysis
  - Suspicious Patterns
  - Risk Assessment
  - Transaction Timeline
- [ ] Version History sidebar shows "Version 1"

### Test 5: SAR Editing
- [ ] Can edit text in any narrative section
- [ ] Enter editor name in "Save New Version" section
- [ ] Enter change description (optional)
- [ ] Click "Save New Version"
- [ ] Success message appears
- [ ] Version History shows "Version 2"
- [ ] Can click on Version 1 to view previous content

### Test 6: SAR Export
- [ ] "Export PDF" button visible
- [ ] Click "Export PDF"
- [ ] PDF file downloads
- [ ] PDF contains all narrative sections with proper formatting
- [ ] "Export JSON" button works
- [ ] JSON file downloads with all data

### Test 7: SAR List
- [ ] Click "SAR Reports" in header navigation
- [ ] Redirected to SAR list page
- [ ] Created SAR appears in the list
- [ ] Table shows: ID, Customer, Account, Status, Versions, Created date
- [ ] "View/Edit" link works
- [ ] Clicking link opens SAR editor

## ✅ API Tests (using Swagger UI)

Visit http://localhost:8000/docs and test:

- [ ] `GET /api/transactions/list` - Returns transactions
- [ ] `POST /api/detect/suspicious` - Returns suspicious groups
- [ ] `GET /api/detect/stats` - Returns statistics
- [ ] `GET /api/sar/list` - Returns SAR narratives
- [ ] All endpoints return 200 status codes

## ✅ Error Handling

- [ ] Upload invalid file (not CSV) - Shows error message
- [ ] Try to save version without editor name - Shows validation error
- [ ] Backend stops, frontend shows connection error
- [ ] Invalid URLs show 404 page

## 🎯 Final Verification

- [ ] Both backend and frontend running simultaneously
- [ ] No console errors in browser (F12 → Console)
- [ ] No errors in backend terminal
- [ ] Can complete full workflow:
  1. Upload transactions ✓
  2. Run detection ✓
  3. Generate SAR ✓
  4. Edit and save version ✓
  5. Export PDF ✓

## 🐛 Common Issues and Solutions

### Issue: Database connection failed
**Solution:**
```powershell
# Check if PostgreSQL is running
Get-Service postgresql*

# If not running, start it:
Start-Service postgresql-x64-XX
```

### Issue: Port 8000 already in use
**Solution:**
```powershell
# Find process using port
netstat -ano | findstr :8000

# Kill the process or change port in main.py
```

### Issue: Port 3000 already in use
**Solution:**
```powershell
# Use different port
npm run dev -- -p 3001
# Then update .env.local NEXT_PUBLIC_API_URL if needed
```

### Issue: Module not found errors (Backend)
**Solution:**
```powershell
# Ensure virtual environment is activated
.\venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: Module not found errors (Frontend)
**Solution:**
```powershell
# Delete node_modules and reinstall
Remove-Item -Recurse -Force node_modules
npm install
```

### Issue: Database tables not created
**Solution:**
```powershell
# Run initialization script
cd backend
python scripts/init_db.py
```

## 📊 Expected Sample Data Results

After uploading `sample_data/transactions.csv`:
- **Total Transactions:** 40
- **Suspicious Groups:** 4-6 groups (depends on thresholds)
- **Common Patterns Detected:**
  - High-value transactions (ACC1001, ACC1004, etc.)
  - Velocity anomalies (ACC1001, ACC1009)
  - Structuring (ACC1003, ACC1009, ACC1014)
  - High-risk recipients (ACC1002, ACC1004, ACC1006)

## ✨ Success Criteria

You should be able to:
- ✅ Upload CSV files with transaction data
- ✅ View transactions in a paginated table
- ✅ Detect suspicious activities automatically
- ✅ Generate professional SAR narratives
- ✅ Edit and save multiple versions
- ✅ View complete audit trail
- ✅ Export SARs as PDF and JSON
- ✅ Navigate between dashboard, SAR list, and editor

If all items are checked, your SAR application is working correctly! 🎉

## 📝 Notes

- First-time setup takes about 15-20 minutes
- Database initialization is required only once
- Keep both backend and frontend terminals running
- Use Ctrl+C to stop servers
- Check logs if something doesn't work as expected

---

**Need help?** Check README.md or QUICKSTART.md for detailed instructions.
