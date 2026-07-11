import { Link } from "react-router-dom";
import "./Home.css";

export default function Home() {
  return (
    <div className="home-container">
      <div className="home-card">
        <h1>Recipe Generator</h1>
        <p>Select how you'd like to generate your recipe:</p>
        <div className="home-buttons">
          <Link to="/text" className="home-btn">From Text</Link>
          <Link to="/image" className="home-btn">From Image</Link>
        </div>
      </div>
    </div>
  );
}
