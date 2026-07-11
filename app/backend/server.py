from flask import Flask, request, jsonify
from flask_cors import CORS
from transformers import AutoModelForCausalLM, AutoTokenizer, T5ForConditionalGeneration, T5Tokenizer
from peft import PeftModel, PeftConfig
from diffusers import StableDiffusionPipeline
from PIL import Image
import torch
import time
import base64
import io

app = Flask(__name__)
CORS(app)


def load_models():
    mistral_lora_adapter_path = "../../generate_recipes_by_ingredients/llm-models/mistral/mistral-model"
    mistral_tokenizer_path = "../../generate_recipes_by_ingredients/llm-models/mistral/mistral-tokenizer"

    peft_config = PeftConfig.from_pretrained(mistral_lora_adapter_path)
    base_model_name = peft_config.base_model_name_or_path

    base_model = AutoModelForCausalLM.from_pretrained(
        base_model_name,
        torch_dtype=torch.float16,
    )

    mistral_model = PeftModel.from_pretrained(base_model, mistral_lora_adapter_path).to("cuda")
    mistral_tokenizer = AutoTokenizer.from_pretrained(mistral_tokenizer_path)
    if mistral_tokenizer.pad_token is None:
        mistral_tokenizer.pad_token = mistral_tokenizer.eos_token

    flan_model = T5ForConditionalGeneration.from_pretrained("../../generate_recipe_titles/flan/flan_question_answer").to("cuda")
    flan_tokenizer = T5Tokenizer.from_pretrained("../../generate_recipe_titles/flan/flan_question_answer")

    image_pipe = StableDiffusionPipeline.from_pretrained("stable-diffusion-v1-5/stable-diffusion-v1-5", torch_dtype=torch.float16).to("cuda")

    return mistral_model, mistral_tokenizer, flan_model, flan_tokenizer, image_pipe


mistral_model, mistral_tokenizer, flan_model, flan_tokenizer, image_pipe = load_models()


def generate_recipe(ingredients_list, max_length=512):
    input_text = ", ".join(ingredients_list)
    prompt = f"Provide a recipe given the ingredients that I have: {input_text}\nInstructions:"
    
    inputs = mistral_tokenizer(prompt, return_tensors="pt", max_length=300, padding=True, truncation=True)
    input_ids = inputs.input_ids.to(mistral_model.device)
    attention_mask = inputs.attention_mask.to(mistral_model.device)

    with torch.inference_mode():
        outputs = mistral_model.generate(
            input_ids,
            attention_mask=attention_mask,
            max_new_tokens=max_length,
            num_beams=2,
            repetition_penalty=1.5,
            temperature=1.0,
            no_repeat_ngram_size=3,
            pad_token_id=mistral_tokenizer.pad_token_id
        )

    recipe = mistral_tokenizer.decode(outputs[0], skip_special_tokens=True)
    if prompt in recipe:
        recipe = recipe.split(prompt)[1].strip()
    return recipe


def generate_recipe_name(recipe_text):
    input_text = "Please provide a title for the following recipe: " + recipe_text
    input_ids = flan_tokenizer(input_text, return_tensors="pt").input_ids.to(flan_model.device)

    output_ids = flan_model.generate(
        input_ids,
        max_new_tokens=30,
        num_beams=5,
        do_sample=False,
        repetition_penalty=3.5,
        length_penalty=1.5,
        early_stopping=True
    )
    title = flan_tokenizer.decode(output_ids[0], skip_special_tokens=True)
    return title


def generate_recipe_image(recipe_title, ingredients_list):
    prompt = f"A realistic photo which represents {recipe_title.lower()}, that was made using {', '.join(ingredients_list)}, plated beautifully and ready to eat."
    generator = torch.Generator("cuda").manual_seed(42)
    image = image_pipe(prompt, generator=generator).images[0]
    return image


def image_to_base64(image: Image.Image):
    buffered = io.BytesIO()
    image.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode("utf-8")


@app.route("/generate", methods=["POST"])
def generate():
    data = request.get_json()
    ingredients = data.get("ingredients", [])

    if not ingredients:
        return jsonify({"error": "Missing ingredient list"}), 400

    print(f"Generating recipe for: {ingredients}")
    start_time = time.time()

    recipe_text = generate_recipe(ingredients)
    title = generate_recipe_name(recipe_text)
    image = generate_recipe_image(title, ingredients)
    image_base64 = image_to_base64(image)

    duration = round(time.time() - start_time, 2)

    return jsonify({
        "title": title,
        "recipe": recipe_text,
        "image_base64": image_base64,
        "duration": duration
    })


if __name__ == "__main__":
    app.run(port=5000)
