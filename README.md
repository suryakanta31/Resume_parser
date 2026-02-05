# Resume Parser API

A robust, secure, and high-performance Resume Parsing system built with FastAPI, React, and PostgreSQL.

## 🚀 Key Features
- **Accurate Extraction**: Custom parsing logic for Experience, Education, Skills, and Projects.
- **Security**: Strict MIME validation, Rate Limiting (10 req/min/IP), and sanitized inputs.
- **Performance**: Asynchronous processing, Database Connection Pooling, and Optimized Cleaners.
- **Clean UI**: Modern React frontend with TailwindCSS.

## 🛠️ Architecture
- **Backend**: FastAPI (Python)
- **Database**: PostgreSQL (SQLAlchemy ORM)
- **Frontend**: React + Vite
- **OCR Engine**: Tesseract + Poppler (Fallback for scanned PDFs)

## 🔧 Setup & Deployment

### Backend
```bash
cd backend
pip install -r requirements.txt
# Ensure Poppler and Tesseract are installed on the system
python -m uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## 🔮 Future Scope & Improvements
1.  **Async Task Queue**: Implement Celery + Redis for offloading heavy OCR tasks to background workers, improving API responsiveness.
2.  **Caching**: Use Redis to cache parsed results for duplicate uploads (checking file hash).
3.  **Advanced NLP**: Integrate a Named Entity Recognition (NER) model (Spacy/HuggingFace) specifically fine-tuned on resumes for better location and organization extraction.
4.  **Containerization**: Dockerize the application for consistent deployment environments.
5.  **Monitoring**: Add Prometheus/Grafana for real-time metrics (request latency, error rates).
6.  **Authentication**: Implement OAuth2/JWT for user accounts to manage their own resume history.

## 🛡️ Security Measures
- **Rate Limiting**: Custom middleware limits requests to prevent DoS.
- **File Validation**: Magic byte detection ensures only valid PDF/DOCX files are processed.
- **Input Sanitization**: All extracted text is cleaned of artifacts before storage.
