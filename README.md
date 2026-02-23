# Ethical Compliance Checker for AI Applications

A full-stack compliance evaluation tool using FastAPI for heuristic machine learning and rules-based scoring, and Next.js for a premium dashboard UI. 

**This project has been unified into a single root directory so `npm run dev` kicks off both servers simultaneously.**

## Tech Stack
- **Frontend**: Next.js (App Router, Tailwind CSS, TypeScript, Recharts, Lucide React)
- **Backend**: Python, FastAPI, Uvicorn, Pydantic

## Getting Started

1. Navigate to the root directory `ethical-compliance-checker`.
2. Install dependencies (Next.js and concurrently):
   ```bash
   npm install
   ```
3. Set up the Python backend (virtual environment):
   ```bash
   cd backend
   python -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   cd ..
   ```
4. Start both the Frontend and Backend simultaneously from the root:
   ```bash
   npm run dev
   ```

## Features
- **Local Heuristic Evaluation**: Uses an un-trained scoring engine to deduct points natively via predefined data.
- **Rule Checker**: Identifies EU AI Act and OECD fairness principle violations based on collected application traits.
- **SaaS Interface**: High-end landing page, dynamic data collection form, and rich results dashboard utilizing `recharts`.
