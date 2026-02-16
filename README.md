# SAR Narrative Generator with Audit Trail

A comprehensive web application for detecting suspicious banking transactions, generating Suspicious Activity Reports (SAR), and maintaining a complete audit trail of all narrative versions.

## 🎯 Features

- **Transaction Upload & Management**: Upload CSV files with transaction data, view and filter transactions
- **Suspicious Activity Detection**: Automated detection using multiple algorithms:
  - High-value transaction detection
  - Velocity anomaly detection (rapid repeated transactions)
  - Structuring detection (similar amounts)
  - High-risk recipient detection
- **SAR Narrative Generator**: Automated generation of professional SAR narratives with:
  - Executive summary
  - Customer behavior analysis
  - Suspicious pattern identification
  - Risk assessment
  - Transaction timeline
- **Audit Trail**: Complete version history with:
  - Automatic versioning on every save
  - Editor name and timestamp tracking
  - Change descriptions
  - Version comparison
- **Export Functionality**: Export SAR reports as PDF or JSON
- **Modern UI**: Clean, responsive interface built with Next.js and TailwindCSS

## 🏗️ Tech Stack

### Backend
- **Framework**: FastAPI
- **Database**: PostgreSQL with SQLAlchemy ORM
- **PDF Generation**: ReportLab
- **Language**: Python 3.9+

### Frontend
- **Framework**: Next.js 14 (App Router)
- **Styling**: TailwindCSS
- **Language**: TypeScript

## 📋 Prerequisites

- Python 3.9 or higher
- Node.js 18 or higher
- PostgreSQL 13 or higher
- npm or yarn package manager

## 🚀 Installation & Setup

### 1. Clone the Repository

```bash
cd d:/SAR
```

### 2. Database Setup

Create a PostgreSQL database:

```sql
CREATE DATABASE sar_db;
CREATE USER postgres WITH PASSWORD 'postgres';
GRANT ALL PRIVILEGES ON DATABASE sar_db TO postgres;
```

### 3. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
copy .env.example .env

# Edit .env and update database connection if needed
# DATABASE_URL=postgresql://postgres:postgres@localhost:5432/sar_db

# Run the application
python main.py
```

The backend API will start at `http://localhost:8000`

API Documentation: `http://localhost:8000/docs`

### 4. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will start at `http://localhost:3000`

## 📁 Project Structure

```
SAR/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── routes/          # API endpoints
│   │   │   │   ├── transactions.py
│   │   │   │   ├── sar.py
│   │   │   │   ├── versions.py
│   │   │   │   ├── detection.py
│   │   │   │   └── export.py
│   │   │   └── schemas/         # Pydantic schemas
│   │   ├── core/                # Configuration & database
│   │   ├── models/              # SQLAlchemy models
│   │   └── services/            # Business logic
│   ├── main.py                  # FastAPI application
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── components/      # React components
│   │   │   ├── sar/             # SAR pages
│   │   │   ├── sar-list/        # SAR list page
│   │   │   └── page.tsx         # Dashboard
│   │   └── lib/                 # Utilities & API client
│   ├── package.json
│   ├── tsconfig.json
│   └── tailwind.config.js
└── sample_data/
    └── transactions.csv          # Sample transaction data
```

## 🔌 API Endpoints

### Transactions
- `POST /api/transactions/upload` - Upload CSV file
- `GET /api/transactions/list` - List transactions (paginated)
- `GET /api/transactions/{transaction_id}` - Get single transaction

### Detection
- `POST /api/detect/suspicious` - Run suspicious activity detection
- `GET /api/detect/stats` - Get detection statistics

### SAR Narratives
- `POST /api/sar/generate` - Generate SAR narrative
- `POST /api/sar/save` - Save new version
- `GET /api/sar/list` - List all SAR narratives
- `GET /api/sar/{sar_id}` - Get SAR by ID
- `PUT /api/sar/{sar_id}` - Update SAR
- `DELETE /api/sar/{sar_id}` - Delete SAR

### Versions (Audit Trail)
- `GET /api/sar/versions/{narrative_id}` - Get all versions
- `GET /api/sar/versions/version/{version_id}` - Get specific version
- `GET /api/sar/versions/compare/{v1}/{v2}` - Compare two versions

### Export
- `GET /api/export/sar/{sar_id}/json` - Export as JSON
- `GET /api/export/sar/{sar_id}/pdf` - Export as PDF

## 📊 Sample Data

A sample CSV file with 40 transactions is provided in `sample_data/transactions.csv`. This includes various suspicious patterns:

- High-value transactions (ACC1001, ACC1004, ACC1010)
- Velocity anomalies (ACC1001, ACC1009)
- Structuring (ACC1003, ACC1009, ACC1014)
- High-risk recipients (ACC1002, ACC1004, ACC1006, ACC1010)

### CSV Format

```csv
transaction_id,account_id,customer_name,transaction_date,transaction_type,amount,recipient_account,recipient_name,description
```

## 🎮 Usage Guide

### 1. Upload Transactions
1. Go to the Dashboard
2. Click "Choose File" and select the CSV file
3. Click "Upload Transactions"

### 2. Detect Suspicious Activity
1. Click "Run Detection" button
2. Review detected suspicious activity groups
3. Click "Generate SAR" on any group

### 3. Edit SAR Narrative
1. The SAR editor opens automatically after generation
2. Edit any section of the narrative
3. Enter your name as editor
4. Add a change description (optional)
5. Click "Save New Version"

### 4. View Version History
1. The version history sidebar shows all versions
2. Click any version to view its content
3. Previous versions can be restored by editing

### 5. Export SAR
1. Open the SAR from the editor or list
2. Click "Export PDF" or "Export JSON"

## 🔧 Configuration

### Backend Configuration (.env)

```env
# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/sar_db

# CORS Origins (Frontend URLs)
CORS_ORIGINS=["http://localhost:3000"]

# Detection Thresholds
HIGH_VALUE_THRESHOLD=10000.0
VELOCITY_TIME_WINDOW_HOURS=24
VELOCITY_COUNT_THRESHOLD=5
STRUCTURED_AMOUNT_TOLERANCE=100.0
```

### Frontend Configuration (.env.local)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

## 🧪 Testing

### Test the Backend API

```bash
# Visit the interactive API documentation
http://localhost:8000/docs
```

### Test with Sample Data

1. Upload `sample_data/transactions.csv`
2. Run detection
3. Generate SAR for detected groups
4. Edit and save versions
5. Export as PDF/JSON

## 🛠️ Development

### Backend Development

```bash
# Run with auto-reload
cd backend
python main.py
```

### Frontend Development

```bash
# Run development server
cd frontend
npm run dev
```

### Build for Production

**Backend:**
```bash
# Use production WSGI server
pip install gunicorn
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

**Frontend:**
```bash
npm run build
npm start
```

## 📝 Database Models

### Transaction
- Stores all transaction data
- Flags suspicious transactions
- Links to SAR narratives

### SARNarrative
- Main SAR report data
- Stores all narrative sections
- Has relationship to versions

### SARVersion
- Audit trail for SAR changes
- Stores complete snapshot of each version
- Tracks editor and change description

## 🎨 UI Pages

1. **Dashboard** (`/`) - Upload transactions, run detection, view transaction table
2. **SAR List** (`/sar-list`) - View all generated SAR reports
3. **SAR Editor** (`/sar/{id}`) - Edit narrative, manage versions, export

## 🔒 Security Considerations

This is a demonstration application. For production use, consider:

- Implementing authentication and authorization
- Adding HTTPS/TLS encryption
- Implementing input validation and sanitization
- Adding rate limiting
- Encrypting sensitive data at rest
- Implementing proper logging and monitoring
- Adding data backup and recovery procedures

## 📄 License

This project is for educational and demonstration purposes.

## 🤝 Contributing

This is a demonstration project. Feel free to fork and modify for your needs.

## 📞 Support

For issues or questions, please refer to the API documentation at `http://localhost:8000/docs`

---

**Built with ❤️ for financial compliance and fraud detection**
