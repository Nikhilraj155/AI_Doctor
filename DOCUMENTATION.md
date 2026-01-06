# MedHolo - Medical Report to Interactive Hologram
## Technical Documentation

**Project Overview**: MedHolo is a modern web application that transforms medical reports into interactive 3D hologram visualizations using AI analysis and advanced frontend rendering.

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Tech Stack](#tech-stack)
3. [Backend Architecture](#backend-architecture)
4. [Frontend Architecture](#frontend-architecture)
5. [Data Flow](#data-flow)
6. [API Endpoints](#api-endpoints)
7. [3D Visualization System](#3d-visualization-system)
8. [AI Integration](#ai-integration)
9. [File Processing](#file-processing)
10. [Security](#security)
11. [Deployment](#deployment)

---

## Architecture Overview

MedHolo follows a **modern full-stack architecture** with clear separation of concerns:

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend API    │    │   AI Services   │
│   (Next.js)     │◄──►│   (FastAPI)      │◄──►│   (OpenRouter)  │
│                 │    │                  │    │                 │
│ ┌─────────────┐ │    │ ┌─────────────┐  │    │ ┌─────────────┐ │
│ │ 3D Engine   │ │    │ │ AI Parser   │  │    │ │ GPT-4/Claude│ │
│ │ (Three.js)  │ │    │ │ OCR & NLP   │  │    │ │ Models      │ │
│ └─────────────┘ │    │ └─────────────┘  │    │ └─────────────┘ │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌──────────────────┐
                       │   Database       │
                       │   (MongoDB)      │
                       │                  │
                       │ ┌─────────────┐  │
                       │ │ User Data   │  │
                       │ │ Reports     │  │
                       │ │ Findings    │  │
                       │ └─────────────┘  │
                       └──────────────────┘
```

**Key Architectural Patterns**:
- **Microservices-ready**: Clean API boundaries
- **Background Processing**: Async report analysis
- **Real-time Updates**: WebSocket-ready architecture
- **Scalable Storage**: Cloud-native file handling

---

## Tech Stack

### Frontend (React/Next.js)
| Technology | Version | Purpose |
|------------|---------|---------|
| **Next.js** | 16.0.10 | React framework with SSR/SSG |
| **React** | 19.2.1 | UI component library |
| **TypeScript** | ^5 | Type safety and development |
| **Tailwind CSS** | ^4 | Utility-first CSS framework |
| **React Three Fiber** | ^9.4.2 | React renderer for Three.js |
| **Drei** | ^10.7.7 | Three.js helpers and components |
| **Postprocessing** | ^3.0.4 | WebGL post-processing effects |
| **Zustand** | ^5.0.9 | State management |
| **Axios** | ^1.13.2 | HTTP client |
| **React Dropzone** | ^14.3.8 | File upload interface |

### Backend (Python/FastAPI)
| Technology | Version | Purpose |
|------------|---------|---------|
| **FastAPI** | 0.115.6 | Modern Python web framework |
| **Uvicorn** | 0.34.0 | ASGI server |
| **Motor** | 3.7.0 | Async MongoDB driver |
| **Beanie** | 1.29.0 | MongoDB ODM |
| **Pydantic** | 2.10.4 | Data validation and serialization |
| **PyTorch/Tesseract** | 0.3.13 | OCR text extraction |
| **Pillow** | 11.1.0 | Image processing |
| **PyPDF2** | 3.0.1 | PDF processing |
| **httpx** | 0.28.1 | Async HTTP client |
| **bcrypt** | 4.2.1 | Password hashing |

### Database & Storage
| Technology | Purpose |
|------------|---------|
| **MongoDB Atlas** | Cloud database for user data and reports |
| **Local File System** | Temporary file storage (uploads/) |
| **GridFS** | Large file storage (planned future feature) |

### AI & External Services
| Service | Purpose |
|---------|---------|
| **OpenRouter** | AI model API (GPT-4, Claude, etc.) |
| **Google Tesseract** | OCR engine for image text extraction |

### Development & DevOps
| Tool | Purpose |
|------|---------|
| **Docker** | Containerization |
| **ESLint** | Code linting |
| **Pytest** | Backend testing |
| **TypeScript** | Frontend type checking |

---

## Backend Architecture

### Core Components

#### 1. **Main Application** (`backend/app/main.py`)
- **Purpose**: FastAPI application entry point
- **Features**:
  - MongoDB connection lifecycle management
  - CORS configuration for frontend communication
  - API router mounting
  - Health check endpoints

#### 2. **Models** (`backend/app/models/`)
- **User Model**: User authentication and profile data
- **Report Model**: Medical report data structure
- **Pydantic Models**: Data validation and serialization schemas

#### 3. **API Routes** (`backend/app/api/v1/`)
- **Authentication Routes**: User registration, login, JWT management
- **Report Routes**: File upload, text input, analysis, visualization data

#### 4. **Services** (`backend/app/services/`)
- **AI Parser**: Medical data extraction using OpenRouter
- **File Handler**: File upload, validation, and storage
- **Report Analyzer**: Background report processing pipeline

#### 5. **Core Utilities** (`backend/app/core/`)
- **Database**: MongoDB connection and configuration
- **Security**: JWT authentication, password hashing
- **Config**: Environment-based configuration management

### Data Models

#### User Model
```python
class User(Document):
    email: Indexed(EmailStr, unique=True)
    hashed_password: str
    full_name: Optional[str] = None
    is_active: bool = True
    created_at: datetime = datetime.utcnow()
```

#### Report Model
```python
class Report(Document):
    user_id: Indexed(PydanticObjectId)
    filename: str
    file_type: str  # pdf, png, jpg, jpeg, text
    file_path: Optional[str] = None
    raw_text: Optional[str] = None
    parsed_data: Optional[ParsedData] = None
    organ_findings: List[OrganFinding] = []
    ai_explanation_simple: Optional[str] = None
    ai_explanation_detailed: Optional[str] = None
    status: str = "uploaded"  # uploaded, processing, analyzed, error
```

#### Parsed Data Structure
```python
class ParsedData(BaseModel):
    patient_info: PatientInfo
    tests: List[TestResult]
    summary: Optional[str] = None
    affected_organs: List[str] = []
```

---

## Frontend Architecture

### Application Structure

```
frontend/src/
├── app/                    # Next.js App Router pages
│   ├── (auth)/            # Authentication pages
│   ├── dashboard/         # Main dashboard
│   ├── upload/            # File upload interface
│   ├── report/[id]/       # Report detail page
│   └── globals.css        # Global styles
├── components/            # Reusable components
│   ├── 3d/               # Three.js components
│   │   ├── HologramScene.tsx    # Main 3D scene
│   │   ├── HumanBody.tsx        # 3D human model
│   │   └── IssueIndicator.tsx   # Visual alerts
│   ├── auth/             # Authentication components
│   ├── ui/               # UI components (buttons, cards, etc.)
│   └── shared/           # Shared utility components
├── lib/                  # Application logic
│   └── api.ts           # API client
├── stores/              # State management
│   └── useAppStore.ts   # Zustand store
└── types/               # TypeScript type definitions
    └── index.ts         # All type definitions
```

### Key Components

#### 1. **HologramScene** (`frontend/src/components/3d/HologramScene.tsx`)
- **Purpose**: Main 3D visualization container
- **Features**:
  - React Three Fiber integration
  - Post-processing effects (Bloom, scanning effects)
  - Lighting and environment setup
  - Orbit controls for user interaction
  - Grid and starfield background effects

#### 2. **HumanBody** (`frontend/src/components/3d/HumanBody.tsx`)
- **Purpose**: 3D human body model with organ highlighting
- **Features**:
  - Organ-specific 3D models (GLB files)
  - Fallback geometric shapes for missing models
  - Severity-based color coding (green/yellow/red)
  - Interactive organ selection
  - Pulsing animations for affected organs
  - Tooltips with medical information

#### 3. **State Management** (`frontend/src/stores/useAppStore.ts`)
- **Purpose**: Global application state using Zustand
- **Managed State**:
  - Authentication tokens
  - Current user information
  - Selected report data
  - UI state (modals, loading states)
  - 3D visualization settings

#### 4. **API Integration** (`frontend/src/lib/api.ts`)
- **Purpose**: Centralized API client
- **Features**:
  - Axios-based HTTP client
  - JWT token management
  - Error handling and retries
  - Type-safe API endpoints

---

## Data Flow

### 1. File Upload Flow
```
User uploads file → Frontend validation → Backend API → File storage → Report creation → Background analysis → AI processing → 3D visualization
```

### 2. Text Input Flow
```
User inputs text → Frontend validation → Backend API → Report creation → Background analysis → AI processing → 3D visualization
```

### 3. Analysis Pipeline
```
Raw text/image → OCR extraction → AI parsing → Medical data structure → Organ mapping → Severity assessment → 3D visualization data
```

### 4. 3D Visualization Flow
```
Organ findings → Color mapping → 3D model loading → Interactive elements → User interaction → Detailed information display
```

---

## API Endpoints

### Authentication Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | User registration |
| POST | `/api/v1/auth/login` | User login with JWT |
| GET | `/api/v1/auth/me` | Get current user |

### Report Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/reports/upload` | Upload PDF/image file |
| POST | `/api/v1/reports/upload-text` | Submit text report |
| GET | `/api/v1/reports` | List user's reports |
| GET | `/api/v1/reports/{id}` | Get specific report |
| DELETE | `/api/v1/reports/{id}` | Delete report |
| POST | `/api/v1/reports/{id}/analyze` | Re-analyze report |
| GET | `/api/v1/reports/{id}/visualization` | Get 3D data |

### Response Structure

#### Report Response
```json
{
  "id": "report_id",
  "filename": "report.pdf",
  "file_type": "pdf",
  "status": "analyzed",
  "parsed_data": {
    "patient_info": {
      "name": "John Doe",
      "age": 45,
      "gender": "male"
    },
    "tests": [
      {
        "name": "Hemoglobin",
        "value": 12.5,
        "unit": "g/dL",
        "status": "mild",
        "affected_organ": "blood"
      }
    ],
    "affected_organs": ["blood", "bone_marrow"]
  },
  "organ_findings": [
    {
      "organ": "heart",
      "severity": "normal",
      "findings": ["Normal size and function"],
      "color": "#39ff14"
    }
  ],
  "ai_explanation_simple": "Patient-friendly explanation...",
  "ai_explanation_detailed": "Clinical interpretation...",
  "created_at": "2024-01-01T00:00:00Z"
}
```

---

## 3D Visualization System

### Technology Stack
- **Three.js**: Core 3D graphics library
- **React Three Fiber**: React integration
- **Drei**: Helper components and utilities
- **Postprocessing**: Visual effects (Bloom, scanlines)

### Visual Features

#### 1. **Holographic Aesthetics**
- **Color Scheme**: Cyberpunk cyan/purple theme
- **Glow Effects**: Neon lighting and emissive materials
- **Scan Lines**: CRT-style visual overlay
- **Grid Floor**: Holographic grid background
- **Particle Effects**: Starfield and bloom effects

#### 2. **Organ Visualization**
- **3D Models**: GLB files for realistic organ representation
- **Fallback Shapes**: Geometric shapes when models unavailable
- **Color Coding**:
  - Green (#39ff14): Normal condition
  - Yellow (#ffff00): Mild abnormality
  - Red (#ff073a): Critical condition
- **Animations**: Pulsing for affected organs

#### 3. **Interactive Features**
- **Orbit Controls**: 360-degree camera movement
- **Organ Selection**: Click to highlight and get details
- **Tooltips**: Hover information display
- **Zoom/Pan**: Full 3D interaction

### Performance Optimization
- **Lazy Loading**: Components load on demand
- **Level of Detail**: Simplified models for distant objects
- **Texture Compression**: Optimized 3D assets
- **Memory Management**: Proper cleanup of Three.js objects

---

## AI Integration

### OpenRouter API Integration

#### Medical Data Extraction
```python
async def extract_medical_data(report_text: str) -> ParsedData:
    prompt = MEDICAL_EXTRACTION_PROMPT.format(report_text=report_text)
    response = await call_openrouter(prompt)
    data = json.loads(response)
    # Parse and structure data
```

#### Prompt Engineering
- **Structured Output**: JSON format for consistent parsing
- **Medical Context**: Specific instructions for medical terminology
- **Error Handling**: Graceful fallback for parsing failures
- **Rate Limiting**: Respect API limits and implement retries

#### AI Explanation Generation
- **Simple Mode**: Patient-friendly explanations
- **Detailed Mode**: Clinical interpretation for professionals
- **Safety Disclaimers**: Clear boundaries about AI limitations

### OCR Processing

#### Image to Text Conversion
```python
def extract_text_from_image(image_path: str) -> str:
    # Convert image to grayscale
    # Apply preprocessing for better OCR accuracy
    # Extract text using Tesseract
    # Return cleaned text
```

#### PDF Processing
- **Text Extraction**: Direct PDF text parsing
- **Image Extraction**: Convert PDF pages to images for OCR
- **Multi-page Support**: Handle multi-page medical reports

---

## File Processing

### Supported Formats
- **PDF**: Medical reports, lab results
- **Images**: PNG, JPG, JPEG (scanned documents)
- **Text**: Direct text input

### Processing Pipeline

#### 1. **File Validation**
- Size limits (10MB maximum)
- Format validation
- Security checks (malware scanning placeholder)

#### 2. **Storage Strategy**
- **Temporary Storage**: Local file system during processing
- **User Isolation**: Files stored in user-specific directories
- **Cleanup**: Automatic cleanup of processed files
- **Future**: Cloud storage integration planned

#### 3. **Text Extraction**
- **PDF**: Direct text extraction with fallback to OCR
- **Images**: OCR processing with preprocessing
- **Text**: Direct processing

### Security Considerations
- **File Type Validation**: Prevent malicious uploads
- **Size Limits**: Prevent storage exhaustion
- **Path Traversal**: Secure file path handling
- **Content Scanning**: Placeholder for malware detection

---

## Security

### Authentication & Authorization
- **JWT Tokens**: Stateless authentication
- **Password Hashing**: bcrypt with salt
- **Token Expiration**: 7-day expiration with refresh
- **CORS**: Strict origin validation

### Data Protection
- **HTTPS**: Required for production deployment
- **Database Security**: MongoDB authentication
- **File Access**: Restricted file system access
- **Sensitive Data**: No medical data stored in logs

### API Security
- **Rate Limiting**: API usage limits
- **Input Validation**: Comprehensive request validation
- **Error Handling**: No sensitive information in error messages
- **API Keys**: Secure storage of external service keys

---

## Deployment

### Local Development

#### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Environment Configuration

#### Backend (.env)
```env
MONGODB_URL=mongodb+srv://<username>:<password>@<cluster>.mongodb.net/medical_db
MONGODB_DB_NAME=medical_db
OPENROUTER_API_KEY=your-openrouter-api-key
JWT_SECRET_KEY=your-secret-key-change-this
AI_MODEL=openai/gpt-4o-mini
```

#### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Production Deployment

#### Docker Support
```yaml
# docker-compose.yml
version: '3.8'
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - MONGODB_URL=mongodb://mongo:27017
      - OPENROUTER_API_KEY=${OPENROUTER_API_KEY}

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://backend:8000
```

### Cloud Deployment Options
- **Vercel**: Frontend deployment with serverless functions
- **AWS/GCP**: Container deployment with managed databases
- **Heroku**: Simple deployment with add-ons
- **DigitalOcean**: Droplet-based deployment

---

## Future Enhancements

### Planned Features
1. **Multi-Organ Models**: More detailed 3D organ models
2. **Time Series**: Historical report comparison
3. **Collaboration**: Share reports with healthcare providers
4. **Mobile App**: React Native or Flutter mobile client
5. **Voice Interface**: Voice-controlled navigation
6. **AR/VR**: Augmented/Virtual reality visualization

### Technical Improvements
1. **Caching**: Redis-based caching for API responses
2. **CDN**: Content delivery network for assets
3. **Microservices**: Service decomposition for scalability
4. **Monitoring**: Application performance monitoring
5. **Testing**: Comprehensive test coverage
6. **CI/CD**: Automated deployment pipeline

---

## Development Guidelines

### Code Style
- **Frontend**: ESLint with TypeScript rules
- **Backend**: PEP 8 with type hints
- **Git**: Conventional commits
- **Documentation**: Comprehensive inline documentation

### Testing Strategy
- **Unit Tests**: Pytest for backend, Jest for frontend
- **Integration Tests**: API endpoint testing
- **E2E Tests**: Cypress for critical user journeys
- **Visual Tests**: Storybook for component testing

### Performance Monitoring
- **Frontend**: Bundle size analysis
- **Backend**: API response time monitoring
- **Database**: Query performance optimization
- **3D**: Frame rate and memory usage monitoring

---

## Support & Maintenance

### Troubleshooting Common Issues

#### File Upload Problems
- Check file size limits
- Verify file format support
- Ensure proper permissions

#### AI Processing Errors
- Check OpenRouter API key
- Verify rate limits
- Review prompt engineering

#### 3D Rendering Issues
- Check browser compatibility
- Verify WebGL support
- Monitor memory usage

### Monitoring & Logging
- **Application Logs**: Structured logging for debugging
- **Error Tracking**: Sentry integration for error monitoring
- **Performance Metrics**: Response time and throughput tracking
- **User Analytics**: Usage patterns and feature adoption

---

## License & Compliance

### Legal Considerations
- **Disclaimer**: This is an educational visualization tool
- **Medical Advice**: Not a substitute for professional medical diagnosis
- **Data Privacy**: HIPAA compliance considerations for production use
- **AI Limitations**: Clear documentation of AI capabilities and limitations

### License
MIT License - see LICENSE file for details

---

## Contact & Support

For technical support, feature requests, or bug reports:
- **GitHub Issues**: https://github.com/your-repo/medholo/issues
- **Documentation**: This file and inline code comments
- **Community**: Developer forums and discussions

---

*This documentation is maintained by the development team and updated regularly to reflect the current state of the application.*