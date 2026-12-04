import { useState } from "react";
import "./App.css";

function App() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleFileChange = (event) => {
    setFile(event.target.files[0]);
    setResult(null);
  };

  const handleUpload = async () => {
    if (!file) {
      alert("Please choose a PDF first.");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    setLoading(true);
    setResult(null);

    try {
      const response = await fetch("http://127.0.0.1:8000/upload-pdf", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();
      setResult(data);
    } catch (error) {
      setResult({
        error: "Something went wrong while summarizing the PDF.",
      });
    } finally {
      setLoading(false);
    }
  };

  const chapterCount = result?.chapter_summaries?.length || 0;

  return (
    <div className="app-shell no-sidebar">
      <main className="main">
        <header className="topbar">
          <div>
            <h1>Chapter-wise PDF Summaries</h1>
            <p className="subtitle">
              Upload a PDF and generate structured summaries with key points.
            </p>
          </div>

          <div className="status-pill">
            <span></span>
            Local API Connected
          </div>
        </header>

        <section className="stats-grid">
          <div className="stat-card">
            <p>Selected File</p>
            <h3>{file ? file.name : "None"}</h3>
          </div>

          <div className="stat-card">
            <p>Status</p>
            <h3>{loading ? "Summarizing" : "Ready"}</h3>
          </div>

          <div className="stat-card">
            <p>Chapters Found</p>
            <h3>{chapterCount}</h3>
          </div>
        </section>

        <section className="workspace">
          <div className="upload-panel">
            <div className="panel-header">
              <div>
                <h2>Upload Document</h2>
                <p>Choose a PDF file to start generating summaries.</p>
              </div>
            </div>

            <label className="upload-box">
              <input
                type="file"
                accept="application/pdf"
                onChange={handleFileChange}
              />

              <div className="upload-content">
                <div className="upload-icon">↑</div>
                <h3>{file ? file.name : "Drop or choose your PDF"}</h3>
                <p>PDF files only. Chapter-wise output depends on the TOC.</p>
              </div>
            </label>

            <button onClick={handleUpload} disabled={loading}>
              {loading ? "Generating Summary..." : "Generate Summary"}
            </button>
          </div>

          <div className="result-panel">
            <div className="panel-header">
              <div>
                <h2>Output</h2>
                <p>Your generated summaries will appear here.</p>
              </div>
            </div>

            {!result && (
              <div className="empty-state">
                <h3>No summary yet</h3>
                <p>Upload a PDF to see chapter summaries here.</p>
              </div>
            )}

            {result?.error && <p className="error">{result.error}</p>}

            {!result?.error && result?.chapter_summaries && (
              <div className="chapters-list">
                {result.chapter_summaries.map((chapter, index) => (
                  <article key={index} className="chapter-card">
                    <div className="chapter-number">{index + 1}</div>

                    <div>
                      <h3>{chapter.chapter_title}</h3>
                      <p>{chapter.chapter_summary}</p>

                      {chapter.key_points && chapter.key_points.length > 0 && (
                        <div className="key-points">
                          <h4>Key Points</h4>
                          <ul>
                            {chapter.key_points.map((point, pointIndex) => (
                              <li key={pointIndex}>{point}</li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  </article>
                ))}
              </div>
            )}

            {!result?.error && result && !result.chapter_summaries && (
              <p>No chapter summaries were returned.</p>
            )}
          </div>
        </section>
      </main>
    </div>
  );
}

export default App;