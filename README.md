# CookSmart - Multimodal AI Cooking Assistant

CookSmart is an end-to-end multimodal AI system that generates personalized recipes from either a list of ingredients or an image of a prepared dish. It was developed as my Bachelor's thesis in Computer Engineering at Politehnica University Timisoara.

## What it does

CookSmart supports two connected workflows:

1. **Ingredient-based generation**
   - accepts a list of ingredients;
   - generates cooking instructions with a fine-tuned Mistral model;
   - creates a concise recipe title with Flan-T5;
   - generates a visual representation of the dish with Stable Diffusion.

2. **Image-based generation**
   - accepts an image of a prepared dish;
   - detects likely ingredients with a fine-tuned Qwen-VL model;
   - forwards the detected ingredients through the recipe and title generation pipeline.

## Highlights

- Built a custom spaCy NER model from 500 manually annotated recipes.
- Achieved **83.7% precision**, **85.3% recall**, and **84.5% F1-score** for ingredient extraction.
- Compared multiple models for recipe generation, including T5, GPT-2, Mistral, Flan-T5, TinyLlama, Llama 2, and Qwen-based models.
- Evaluated generated instructions with ROUGE, BLEU, METEOR, and BERTScore.
- Fine-tuned Qwen-VL with LoRA and 4-bit quantization for visual ingredient detection.
- Integrated the model pipelines into a React frontend and Flask API.

## Architecture

```text
Ingredient list
    -> Mistral recipe generation
    -> Flan-T5 title generation
    -> Stable Diffusion image generation

Dish image
    -> Qwen-VL ingredient detection
    -> Mistral recipe generation
    -> Flan-T5 title generation
```

## Repository structure

```text
detect_ingredients_from_images/    Qwen-VL ingredient detection notebook
generate_images_from_recipes/      Stable Diffusion experiments
generate_recipe_titles/            Flan-T5 title generation notebook
generate_recipes_by_ingredients/   Mistral recipe generation notebook
ingredients_extraction_NER/         Custom spaCy NER training
pipelines/                          Text-input and image-input pipelines
recipe-app/                         React frontend and Flask backend
docs/                               Thesis, presentation, and demo
```

## Technologies

Python, PyTorch, Hugging Face Transformers, PEFT, LoRA, spaCy, Qwen-VL, Stable Diffusion, React, Vite, Flask, NumPy, and Pandas.

## Running the frontend

Requirements: Node.js and npm.

```bash
cd recipe-app
npm install
npm run dev
```

The frontend is served by Vite, normally at `http://localhost:5173`.

## Running the backend

The inference backend requires Python, a CUDA-capable GPU, and local copies of the fine-tuned adapters. Model weights and training checkpoints are intentionally excluded from this repository because of their size.

```bash
cd recipe-app/backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python server.py
```

Before starting the backend, update the adapter paths in `recipe-app/backend/recipe_pipeline.py` or `recipe-app/backend/server.py` to match your local model directory.

## Research notebooks

The model-specific directories preserve the structure used during thesis development and contain the final notebooks for:

- custom ingredient NER;
- Mistral recipe generation;
- Flan-T5 title generation;
- Qwen-VL ingredient detection;
- diffusion-based dish image generation;
- text-input and image-input pipeline experiments.

Notebook outputs are retained when they help document the experiments. Datasets, model weights, optimizer states, intermediate checkpoints, and experiment logs are excluded.

## Results and limitations

The system generates coherent recipes when the supplied ingredients are compatible and can infer plausible ingredients from clear dish images. Performance decreases for visually complex dishes or unusual ingredient combinations, where the multimodal model may infer unnecessary ingredients.

The text pipeline takes approximately one minute in the documented setup, while the image pipeline takes approximately two minutes. Inference time depends strongly on GPU hardware and model configuration.

## Documentation

- [Bachelor's thesis](docs/thesis.pdf)
- [Presentation](docs/presentation.pptx)
- [Demo video](docs/demo.mp4)

## Author

Alexandra-Maria Tugurlan  
Computer Engineering, Politehnica University Timisoara  
[GitHub profile](https://github.com/atugurlan)

## License

The source code in this repository is available under the MIT License. Third-party models and datasets remain subject to their respective licenses and terms of use.
