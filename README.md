# Chapter-wise PDF Summarizer

`A full-stack web application that lets users upload a PDF and generate chapter-wise summaries using a local Llama model through Ollama. 
The project has a React frontend for uploading PDFs and viewing results, a FastAPI backend for handling uploads, and a Python summarization pipeline that extracts chapters from the PDF table of contents and summarizes each chapter.` 

## Features
- Upload PDF files through a clean React interface
- Send PDFs from the frontend to a local FastAPI backend
- Extract chapter information from the embedded PDF table of contents
- Clean extracted text by removing empty lines, repeated headers, and page-number patterns
- Summarize small chapters directly
- Split large chapters into chunks for better processing
- Run chunk summaries in parallel using ThreadPoolExecutor
- Return structured JSON output with chapter titles, summaries, and key points where available
- Display generated chapter summaries in the frontend

## Tech Stack
### Frontend
```
- React
- Vite
- JavaScript
- CSS
```
  
### Backend
```
- FastAPI
- Python
- PyMuPDF
- Requests
- Ollama
- Llama 3.2 3B
```

## Project Structure

```text
project-root/
│
├── frontend/
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── App.css
│   │
│   ├── package.json
│   └── vite.config.js
│
├── backend/
│   ├── main.py
│   ├── llama_chapter.py
│   ├── not_parallel.py
│   └── uploads/
│
└── README.md
```

## How It Works
- The user selects a PDF in the React frontend.
- The frontend sends the file to the FastAPI backend using a POST request to: http://127.0.0.1:8000/upload-pdf
- The backend saves the uploaded PDF inside the uploads/ folder.
- The backend calls summarize_book_chapter_wise() from llama_chapter.py.
- PyMuPDF opens the PDF and reads its embedded table of contents.
- The code detects main chapter headings from the table of contents.
- Chapters such as contents, references, bibliography, glossary, and index are skipped.
- Text is extracted chapter by chapter.
- Small chapters are summarized directly.
- Large chapters are split into chunks.
- Chunk summaries are processed in parallel using up to 3 workers.
- The result is returned to the frontend as JSON.
- The frontend displays the summaries in chapter cards.

## Requirements
**Before running the project, make sure you have:**
- Python 3.10 or newer
- Node.js and npm
- Ollama installed
- The llama3.2:3b model pulled in Ollama
#### Pull the Ollama model:
- ollama pull llama3.2:3b
#### Make sure Ollama is running:
- ollama serve

## Backend Setup
#### Go to the backend folder:
- cd backend
#### Create and activate a virtual environment:
- python3 -m venv venv
- source venv/bin/activate
#### Install the required Python packages:
- pip install fastapi uvicorn python-multipart pymupdf requests
#### Run the FastAPI server:
- python -m uvicorn main:app --reload
#### The backend should now be running at: http://127.0.0.1:8000

## Frontend Setup
#### Open a new terminal and go to the frontend folder:
- cd frontend
#### Install dependencies:
- npm install
#### Run the React development server:
- npm run dev
#### The frontend should now be running at: http://localhost:5173

## Important Notes
- The current model is set to llama3.2:3b.
- Large PDFs can take longer to summarize because each chapter may be split into multiple chunks.
- The parallel version uses max_workers = 3 so the laptop does not run too many Llama requests at the same time.
- For very large chunked chapters, the current optimized version joins chunk summaries together and leaves key_points empty unless the direct chapter summary path is used.

## Configuration
- You can change the model in llama_chapter.py: model = "llama3.2:3b"
- You can change the number of parallel workers: max_workers = 3
- You can also adjust the chunk size by changing: chunks = chunk_text(chapter_text, max_chars=18000)
- Larger chunks may reduce the number of model calls, but they may also increase the chance of hitting context limits or producing weaker summaries.
