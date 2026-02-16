# Quick Start Guide

## Prerequisites Check
- [ ] Python 3.9+ installed
- [ ] Node.js 18+ installed  
- [ ] PostgreSQL installed and running
- [ ] Git installed (optional)

## Setup Steps

### 1. Database Setup (5 minutes)

Open PostgreSQL command line or pgAdmin:

```sql
CREATE DATABASE sar_db;
```

### 2. Backend Setup (5 minutes)

```powershell
# Navigate to backend
cd d:\SAR\backend

# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
copy .env.example .env

# Edit .env if your PostgreSQL credentials are different
# Default: DATABASE_URL=postgresql://postgres:postgres@localhost:5432/sar_db

# Start backend server
python main.py
```

✅ Backend should now be running at http://localhost:8000

### 3. Frontend Setup (5 minutes)

Open a NEW PowerShell window:

```powershell
# Navigate to frontend
cd d:\SAR\frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

✅ Frontend should now be running at http://localhost:3000

### 4. Test the Application (5 minutes)

1. Open browser: http://localhost:3000
2. Upload the sample file: `d:\SAR\sample_data\transactions.csv`
3. Click "Run Detection"
4. Click "Generate SAR" on any suspicious group
5. Edit the narrative and save a version
6. Export as PDF or JSON

## Troubleshooting

### Backend won't start
- Check PostgreSQL is running
- Verify database connection in `.env` file
- Check port 8000 is not in use

### Frontend won't start
- Check Node.js version: `node --version` (should be 18+)
- Delete `node_modules` and run `npm install` again
- Check port 3000 is not in use

### Database connection error
```powershell
# Test PostgreSQL connection
psql -U postgres -d sar_db
```

### Port already in use
- Backend: Change port in `main.py` (last line)
- Frontend: Use `npm run dev -- -p 3001`

## Default Credentials

**Database:**
- User: postgres
- Password: postgres
- Database: sar_db
- Port: 5432

## API Documentation

Once backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Need Help?

1. Check the main README.md for detailed documentation
2. Review API docs at http://localhost:8000/docs
3. Check browser console for frontend errors
4. Check backend terminal for API errors
