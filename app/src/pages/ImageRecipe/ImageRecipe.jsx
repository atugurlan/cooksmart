import { useState } from "react";
import "./ImageRecipe.css";

export default function ImageRecipe() {
  const [fileName, setFileName] = useState("");
  const [recipe, setRecipe] = useState(null);
  const [loading, setLoading] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);

  const handleDrop = (e) => {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    handleFile(file);
  }

  const handleFile = (file) => {
    if (!file) return;
    setFileName(file.name);
    setSelectedFile(file);
    setImagePreview(URL.createObjectURL(file));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!selectedFile) return;
  
    const fileInput = document.querySelector('input[type="file"]');
    const file = fileInput.files[0];
  
    if (!file) return;
  
    const formData = new FormData();
    formData.append("image", file);

    setLoading(true);
    setRecipe(null);
  
    try {
      const res = await fetch("http://localhost:5000/generate_from_image", {
        method: "POST",
        body: formData,
      });
  
      const data = await res.json();
  
      if (data.error) {
        console.error("Server error:", data.error);
        return;
      }
  
      const steps = data.recipe
        .split("\n")
        .map((line) => line.trim())
        .filter((line) => line.length > 0);
  
      setRecipe({
        title: data.title,
        ingredients: data.ingredients,
        steps,
      });
    } catch (err) {
      console.error("Error:", err);
    } finally {
      setLoading(false);
    }
  };
  

  return (
    <div className="image-container">
      <div className="image-left-panel">
        <div className="image-left-content">
          <h3>📸 Upload Image</h3>
          <div
            className="dropzone"
            onDrop={handleDrop}
            onDragOver={(e) => e.preventDefault()}
            onClick={() => document.getElementById("fileInput").click()}
          >
            <input
              type="file"
              id="fileInput"
              accept="image/*"
              style={{ display: "none" }}
              onChange={(e) => handleFile(e.target.files[0])}
            />

            {imagePreview ? (
                <>
                  <img
                    src={imagePreview}
                    alt="Preview"
                    className="preview-image"
                  />
                  <p style={{ marginTop: "0.5rem", fontSize: "0.9rem" }}>
                    Selected: {fileName}
                  </p>
                </>
              ) : (
                <>
                  <div style={{ fontSize: "2.5rem" }}>🖼️</div>
                  <p>Click or drag and drop an image here</p>
                </>
              )}
          </div>
          <button onClick={handleSubmit} className="image-btn" disabled={loading}>
            {loading ? "Generating..." : "Generate Recipe"}
          </button>
        </div>
      </div>

      <div className="image-right-panel">
        {loading ? (
          <p className="placeholder">Generating recipe... ⏳</p>
        ) :
        recipe ? (
          <div className="image-result-box">
            <h2>{recipe.title}</h2>
            <strong>Ingredients:</strong>
            <ul>{recipe.ingredients.map((item, i) => <li key={i}>{item}</li>)}</ul>
            <strong>Steps:</strong>
            <p>{recipe.steps.map((step, i) => <p key={i}>{step}</p>)}</p>
          </div>
        ) : (
          <p className="placeholder">Upload an image and click "Generate Recipe"</p>
        )}
      </div>
    </div>
  );
}
