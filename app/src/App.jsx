import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import Home from './pages/Home/Home'
import TextRecipe from './pages/TextRecipe/TextRecipe'
import ImageRecipe from './pages/ImageRecipe/ImageRecipe'

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/text" element={<TextRecipe />} />
        <Route path="/image" element={<ImageRecipe />} />
      </Routes>
    </Router>
  )
}

export default App
