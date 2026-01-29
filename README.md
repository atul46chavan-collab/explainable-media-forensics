# Explainable Media Forensics System

## Project Structure

This project is organized into several key modules to ensure a clear separation of concerns between backend logic, machine learning models, and frontend interfaces.

### 🏛️ Directory Layout

```
Explainable-Media-Forensics/
├── backend/            # Flask server and core application logic
│   ├── app.py          # Main application entry point
│   ├── routes/         # API endpoint definitions and route logic
│   ├── services/       # Core business logic (classification, report generation)
│   ├── database/       # Database connection and models
│   ├── utils/          # Shared utility functions
│   └── requirements.txt # Backend dependencies
│
├── ml/                 # Machine Learning resources
│   ├── training/       # Model training scripts and datasets
│   ├── model/          # Serialized trained models (.pkl)
│   └── features/       # Feature extraction and preprocessing logic
│
├── frontend/           # React-based user interface
│
├── uploads/            # Temporary storage for uploaded media
│   ├── images/         # Uploaded forensic image artifacts
│   └── videos/         # Uploaded forensic video artifacts
│
├── docs/               # System documentation and test results
│
└── README.md           # Project overview
```

## Getting Started

### Backend
1. Navigate to `backend/`
2. Install dependencies: `pip install -r requirements.txt`
3. Start the server: `python app.py`

### Frontend
1. Navigate to `frontend/`
2. Install dependencies: `npm install`
3. Run dev server: `npm run dev`

---
*Maintained by forensic engineering team.*
