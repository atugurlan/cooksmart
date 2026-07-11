import { useState } from "react";
import "./TextRecipe.css";

export default function TextRecipe() {
  const [ingredients, setIngredients] = useState([]);
  const [input, setInput] = useState("");
  const [recipe, setRecipe] = useState(null);
  const [warning, setWarning] = useState("");
  const [loading, setLoading] = useState(false);

  const handleAdd = () => {
    const trimmed = input.trim().toLowerCase();
    if (!trimmed) return;

    const alreadyExists = ingredients.some(
      (ing) => ing.toLowerCase() === trimmed
    );

    if (alreadyExists) {
      setWarning("⚠️ This ingredient is already in the list.");
      return;
    }

    if (ingredients.length >= 20) {
      setWarning("⚠️ Maximum of 20 ingredients reached.");
      return;
    }

    setIngredients([...ingredients, trimmed]);
    setInput("");
    setWarning("");
  };

  const handleDelete = (item) => {
    setIngredients(ingredients.filter((ing) => ing !== item));
    setWarning("");
  };

  const handleGenerate = async () => {
    if (ingredients.length === 0) {
      setWarning("⚠️ Add at least one ingredient.");
      return;
    }

    setLoading(true);
    setRecipe(null);
    setWarning("");

    try {
      const res = await fetch("http://localhost:5000/generate_from_text", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ ingredients }),
      });

      const data = await res.json();

      if (data.error) {
        setWarning("Error: " + data.error);
      } else {
        const steps = data.recipe
          .split("\n")
          .map((line) => line.trim())
          .filter((line) => line.length > 0);

        setRecipe({
          title: data.title,
          ingredients,
          steps,
          image: data.image,
        });
      }
    } catch (err) {
      console.error(err);
      setWarning("Failed to generate recipe. Check server connection.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="text-container">
      <div className="left-panel">
        <div className="left-panel-content">
          <h3>👩‍🍳 Add Ingredients</h3>

          <div className="input-group">
            <input
              type="text"
              placeholder="e.g., chicken"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleAdd()}
            />
            <button onClick={handleAdd} disabled={ingredients.length >= 20}>
              Add
            </button>
          </div>

          {warning && <div className="warning-message">{warning}</div>}

          <div className="tag-list">
            {ingredients.map((item, index) => (
              <span key={index} className="tag">
                {item}
                <button onClick={() => handleDelete(item)}>×</button>
              </span>
            ))}
          </div>

          <button
            onClick={handleGenerate}
            className="generate-btn"
            disabled={loading}
          >
            {loading ? "Generating..." : "Generate Recipe"}
          </button>
        </div>
      </div>

      <div className="right-panel">
        {loading ? (
          <p className="placeholder">Generating recipe... ⏳</p>
        ) : recipe ? (
          <div className="recipe-box">
            <h2>{recipe.title}</h2>
            {recipe.image ? (
              <img
                src={`data:image/png;base64,${recipe.image}`}
                alt="Generated dish"
                className="recipe-image"
              />
            ): (
              <p>No image available</p>
            )}
            <strong>Ingredients:</strong>
            <ul>{recipe.ingredients.map((i, idx) => <li key={idx}>{i}</li>)}</ul>
            <strong>Steps:</strong>
            <div>
              {recipe.steps.map((s, idx) => (
                <p key={idx}>{s}</p>
              ))}
            </div>
          </div>
        ) : (
          <p className="placeholder">Add ingredients and click "Generate Recipe"</p>
        )}
      </div>
    </div>
  );
}
