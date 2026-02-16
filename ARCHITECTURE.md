# SAR Application Architecture

## System Overview

The SAR Narrative Generator is a full-stack web application designed to detect suspicious banking transactions and generate comprehensive Suspicious Activity Reports (SARs) with complete audit trail functionality.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend Layer                        │
│                     (Next.js + TypeScript)                   │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  Dashboard   │  │  SAR List    │  │  SAR Editor  │      │
│  │    Page      │  │    Page      │  │    Page      │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│                                                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ FileUpload   │  │ Transaction  │  │  Detection   │      │
│  │  Component   │  │    Table     │  │    Panel     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│                                                               │
│  ┌──────────────────────────────────────────────────┐       │
│  │           API Client (lib/api.ts)                 │       │
│  └──────────────────────────────────────────────────┘       │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ HTTP/REST API
                            │
┌─────────────────────────────────────────────────────────────┐
│                      Backend Layer                           │
│                    (FastAPI + Python)                        │
├─────────────────────────────────────────────────────────────┤
│  API Routes Layer                                            │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌──────────┐│
│  │Transactions│ │    SAR     │ │  Versions  │ │ Detection││
│  │   Router   │ │   Router   │ │   Router   │ │  Router  ││
│  └────────────┘ └────────────┘ └────────────┘ └──────────┘│
│                                                               │
│  Services Layer (Business Logic)                             │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌──────────┐│
│  │Transaction │ │ Detection  │ │ Narrative  │ │ Version  ││
│  │  Service   │ │  Service   │ │  Service   │ │ Service  ││
│  └────────────┘ └────────────┘ └────────────┘ └──────────┘│
│                                                               │
│  Models Layer (SQLAlchemy ORM)                               │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐              │
│  │Transaction │ │    SAR     │ │    SAR     │              │
│  │   Model    │ │ Narrative  │ │  Version   │              │
│  └────────────┘ └────────────┘ └────────────┘              │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ SQLAlchemy ORM
                            │
┌─────────────────────────────────────────────────────────────┐
│                     Database Layer                           │
│                      (PostgreSQL)                            │
├─────────────────────────────────────────────────────────────┤
│  ┌────────────┐ ┌────────────┐ ┌────────────┐              │
│  │transactions│ │    sar_     │ │    sar_    │              │
│  │   table    │ │ narratives │ │  versions  │              │
│  └────────────┘ └────────────┘ └────────────┘              │
└─────────────────────────────────────────────────────────────┘
```

## Component Breakdown

### Frontend Components

#### 1. Pages
- **Dashboard (`/`)**: Main landing page with upload, detection, and transaction table
- **SAR List (`/sar-list`)**: Lists all generated SAR reports
- **SAR Editor (`/sar/[id]`)**: Edit SAR narratives and manage versions

#### 2. Components
- **FileUpload**: CSV file upload with validation
- **TransactionTable**: Paginated transaction display with filtering
- **DetectionPanel**: Suspicious activity detection trigger
- **VersionHistory**: Audit trail sidebar showing all versions

#### 3. Utilities
- **API Client**: Centralized API communication
- **Type Definitions**: TypeScript interfaces for all data structures
- **Utility Functions**: Formatting, date handling, styling helpers

### Backend Architecture

#### 1. API Routes (`app/api/routes/`)
- **transactions.py**: 
  - Upload CSV files
  - List/filter transactions
  - Mark suspicious
  
- **sar.py**: 
  - Generate SAR narratives
  - Save new versions
  - CRUD operations
  
- **versions.py**: 
  - Get version history
  - Compare versions
  - Version management
  
- **detection.py**: 
  - Run detection algorithms
  - Get statistics
  
- **export.py**: 
  - Export as JSON
  - Export as PDF

#### 2. Services (`app/services/`)

**TransactionService**:
- Parse CSV files
- Store transactions in database
- Retrieve and filter transactions
- Mark transactions as suspicious

**DetectionService**:
- High-value transaction detection
- Velocity anomaly detection
- Structuring detection
- High-risk recipient detection

**NarrativeService**:
- Generate executive summary
- Analyze customer behavior
- Identify suspicious patterns
- Create risk assessment
- Build transaction timeline
- Assemble full narrative

**SARService**:
- CRUD operations for SAR narratives
- Update narrative content

**VersionService**:
- Create new versions
- Retrieve version history
- Compare versions
- Track changes

#### 3. Models (`app/models/`)

**Transaction**:
```python
- id, transaction_id, account_id
- customer_name, transaction_date
- transaction_type, amount
- recipient info
- is_suspicious, suspicion_reason
- timestamps
```

**SARNarrative**:
```python
- id, account_id, customer_name
- summary, customer_behavior
- suspicious_pattern, risk_explanation
- transaction_timeline, full_narrative
- status (draft/submitted/archived)
- timestamps
- versions (relationship)
```

**SARVersion**:
```python
- id, narrative_id, version_number
- editor_name, change_description
- complete snapshot of all fields
- created_at
```

## Data Flow

### 1. Transaction Upload Flow
```
User uploads CSV → FileUpload Component → API Client
    → POST /api/transactions/upload → TransactionService
    → Parse CSV → Validate → Store in DB → Return count
```

### 2. Detection Flow
```
User clicks "Run Detection" → DetectionPanel → API Client
    → POST /api/detect/suspicious → DetectionService
    → Load all transactions → Run 4 algorithms
    → Group by account → Mark suspicious in DB
    → Return suspicious groups
```

### 3. SAR Generation Flow
```
User clicks "Generate SAR" → DetectionPanel → API Client
    → POST /api/sar/generate → NarrativeService
    → Load suspicious transactions → Generate all sections
    → Assemble full narrative → Store in DB
    → Create Version 1 → Return SAR
    → Navigate to Editor
```

### 4. Version Saving Flow
```
User edits narrative → Clicks "Save Version" → API Client
    → POST /api/sar/save → SARService & VersionService
    → Update narrative → Create new version snapshot
    → Increment version number → Store in DB → Return success
```

### 5. Export Flow
```
User clicks "Export PDF" → Open new window
    → GET /api/export/sar/{id}/pdf → ExportService
    → Load SAR → Generate PDF with ReportLab
    → Stream PDF file → Browser downloads
```

## Detection Algorithms

### 1. High-Value Detection
- Threshold: $10,000 (configurable)
- Groups transactions by account
- Flags accounts with transactions exceeding threshold
- Calculates total exposure

### 2. Velocity Anomaly Detection
- Time window: 24 hours (configurable)
- Count threshold: 5 transactions (configurable)
- Detects rapid repeated transactions
- Identifies potential breaking-down schemes

### 3. Structuring Detection
- Tolerance: $100 (configurable)
- Groups similar amounts within tolerance
- Requires 3+ similar transactions
- Detects potential threshold avoidance

### 4. High-Risk Recipient Detection
- Predefined list of high-risk entities
- Detects transfers to suspicious recipients
- Pattern matching on recipient names
- Flags for enhanced due diligence

## Database Schema

### relationships
```
SARNarrative 1 ──── * SARVersion
      (one-to-many: versions)
```

### Indexes
- transaction_id (unique)
- account_id
- is_suspicious
- narrative_id (in versions)

## Security Considerations

### Current Implementation
- CORS protection with allowed origins
- Input validation via Pydantic schemas
- SQL injection prevention via ORM
- File type validation for uploads

### Production Requirements
- Add authentication (JWT/OAuth)
- Implement role-based access control
- Add HTTPS/TLS
- Encrypt sensitive data at rest
- Add rate limiting
- Implement audit logging
- Add data encryption in transit
- Secure environment variables

## Performance Optimizations

### Implemented
- Database connection pooling
- Pagination for large datasets
- Efficient bulk operations
- Index optimization

### Future Enhancements
- Redis caching for frequently accessed data
- Background job processing for large uploads
- Database query optimization
- CDN for static assets
- Load balancing for high traffic

## Scalability Path

### Horizontal Scaling
- Stateless API design allows multiple backend instances
- Database connection pooling
- Frontend static generation

### Vertical Scaling
- Database optimization
- Caching layer
- Background workers for heavy operations

## Technology Choices Rationale

### FastAPI (Backend)
- High performance (async support)
- Automatic API documentation
- Type safety with Pydantic
- Easy to learn and deploy

### PostgreSQL (Database)
- ACID compliance (critical for financial data)
- Rich query capabilities
- Mature ecosystem
- Strong reliability

### Next.js (Frontend)
- Server-side rendering support
- File-based routing
- Built-in optimization
- Great developer experience

### TailwindCSS (Styling)
- Rapid UI development
- Consistent design system
- Small bundle size
- Highly customizable

## Deployment Recommendations

### Development
- Docker Compose for local development
- Environment-based configuration
- Hot reload for both frontend/backend

### Production
- Docker containers
- Kubernetes for orchestration
- Managed PostgreSQL (AWS RDS, Azure Database)
- CDN for frontend (Vercel, Netlify)
- API Gateway for backend
- Monitoring (Prometheus, Grafana)
- Logging (ELK stack)

## Future Enhancements

### Functional
- Machine Learning-based anomaly detection
- Network analysis for related accounts
- Real-time monitoring dashboard
- Email notifications for new detections
- Webhook integrations
- Multi-user collaboration
- Comments and annotations

### Technical
- GraphQL API option
- WebSocket for real-time updates
- Mobile app (React Native)
- Advanced search and filtering
- Data visualization charts
- Automated testing suite
- CI/CD pipeline

## Code Quality Standards

### Backend
- Type hints throughout
- Comprehensive docstrings
- Separation of concerns (MVC pattern)
- DRY principles
- Error handling

### Frontend
- TypeScript for type safety
- Component modularity
- Reusable utilities
- Consistent naming
- Responsive design

## Testing Strategy

### Recommended Tests
- Unit tests for services
- Integration tests for API endpoints
- E2E tests for critical workflows
- Performance tests for detection algorithms
- Security tests for vulnerabilities

---

This architecture supports the current requirements while being extensible for future enhancements. The clean separation of concerns and modular design allow for easy maintenance and feature additions.
