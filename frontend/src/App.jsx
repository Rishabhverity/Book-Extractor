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

  return (
    <div className="page">
      <div className="card">
        <h1>Chapter-wise PDF Summaries</h1>
        <p>Upload a PDF and generate chapter-wise summaries using Llama.</p>

        <input
          type="file"
          accept="application/pdf"
          onChange={handleFileChange}
        />

        <button onClick={handleUpload} disabled={loading}>
          {loading ? "Summarizing..." : "Upload PDF"}
        </button>

        {result && (
          <div className="result">
            <h2>Output</h2>

            {result.error && <p className="error">{result.error}</p>}

            {!result.error && result.chapter_summaries && (
              <div>
                {result.chapter_summaries.map((chapter, index) => (
                  <div key={index} className="chapter">
                    <h3>{chapter.chapter_title}</h3>

                    <p>{chapter.chapter_summary}</p>

                    {chapter.key_points && chapter.key_points.length > 0 && (
                      <>
                        <h4>Key Points</h4>
                        <ul>
                          {chapter.key_points.map((point, pointIndex) => (
                            <li key={pointIndex}>{point}</li>
                          ))}
                        </ul>
                      </>
                    )}
                  </div>
                ))}
              </div>
            )}

            {!result.error && !result.chapter_summaries && (
              <p>No chapter summaries were returned.</p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;