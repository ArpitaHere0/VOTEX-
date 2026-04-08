# VOTEX Biometric E-Voting System

VOTEX is a secure, decentralized e-voting platform that implements a robust **Face Recognition** biometric verification process to ensure "one person, one vote" and prevent electoral fraud. The system is designed to be lightweight, secure, and **Docker-ready** for easy deployment.

## 📁 Project Structure

The project is organized into modular directories for clear separation of concerns:

```text
VOTEX/
├── backend/                # Core Flask logic & API services
│   ├── app.py              # Main entry point & Flask configuration
│   ├── auth_routes.py      # Registration & Face Auth endpoints
│   ├── vote_routes.py      # Voting process & validation
│   ├── admin_routes.py     # Administrative dashboard APIs
│   ├── database.py         # PostgreSQL connection management
│   ├── database_schema.sql # SQL schema for the system
│   ├── face_auth.py        # Face detection (MTCNN) & embeddings (FaceNet)
│   ├── reset_db.py         # Database initialization utility
│   └── requirements.txt    # Python dependencies
├── frontend/               # UI components
│   ├── static/             # CSS and JavaScript assets
│   └── templates/          # HTML pages (Index, Vote, Admin, Registration)
├── votex_env/              # Local Python virtual environment
└── README.md               # This project documentation
```

## 🏗️ System Workflow

### 1. Registration Phase
- **Details**: Voter inputs personal data (ID, Name, Age, Gender).
- **Face Capture**: Browser captures a webcam image; the backend generates a **128-D embedding** using MTCNN and FaceNet.
- **Data Storage**: The face embedding and voter details are stored securely in a PostgreSQL database.

### 2. Authentication & Voting Phase
The system enforces a strict verification sequence:
1.  **Face Verification**: Captured photo must match the stored embedding within a threshold of `< 0.5` euclidean distance.
2.  **Double Voting Check**: System validates that the voter has not already cast a ballot.
3.  **Vote Casting**: Upon successful match, the voter is redirected to the voting panel to select a candidate.

## 🚀 Getting Started

### Software (Flask Backend)
1.  Ensure **PostgreSQL** is installed and running.
2.  Navigate to the `backend/` directory:
    ```bash
    cd backend
    ```
3.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
4.  Initialize the database:
    ```bash
    python reset_db.py
    ```
5.  Run the server:
    ```bash
    python app.py
    ```

## 🔐 Security Features
- **Face Liveness**: Confidence checks during detection using MTCNN.
- **Encrypted Embeddings**: Faces are stored as numerical embeddings, never as raw images.
- **Audit Trails**: Every authentication attempt is logged with timestamp, status, and distance metrics.
- **Docker Ready**: Decoupled from physical hardware for easy containerization.
