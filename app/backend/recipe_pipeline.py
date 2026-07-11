from transformers import AutoModelForCausalLM, AutoTokenizer, T5ForConditionalGeneration, T5Tokenizer, Qwen2VLForConditionalGeneration, Qwen2VLProcessor
from peft import PeftModel, PeftConfig
from diffusers import AutoPipelineForText2Image
import torch
from qwen_vl_utils import process_vision_info
import json


def load_models():
    print("CUDA:", torch.cuda.is_available())
    print("GPU:", torch.cuda.get_device_name(0))
    print("Torch version:", torch.__version__)
    print("CUDA version:", torch.version.cuda)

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

    image_pipe = AutoPipelineForText2Image.from_pretrained("stabilityai/sdxl-turbo", torch_dtype=torch.float16, variant="fp16").to("cuda")

    qwen_model = Qwen2VLForConditionalGeneration.from_pretrained(
        "Qwen/Qwen2-VL-7B-Instruct",
        device_map="cuda",
        torch_dtype=torch.bfloat16,
    )

    adapter_path = "../../detect_ingredients_from_images/qwen2-7b-instruct"
    qwen_model.load_adapter(adapter_path)   

    qwen_processor = Qwen2VLProcessor.from_pretrained("Qwen/Qwen2-VL-7B-Instruct")


    return mistral_model, mistral_tokenizer, flan_model, flan_tokenizer, image_pipe, qwen_model, qwen_processor


def generate_recipe(ingredients_list, mistral_model, mistral_tokenizer, max_length=512):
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
            num_beams=3,
            repetition_penalty=1.5,
            temperature=1.0,
            no_repeat_ngram_size=3,
            pad_token_id=mistral_tokenizer.pad_token_id
        )

    recipe = mistral_tokenizer.decode(outputs[0], skip_special_tokens=True)
    return recipe.split(prompt)[1].strip() if prompt in recipe else recipe


def generate_recipe_name(recipe_text, flan_model, flan_tokenizer):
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

    return flan_tokenizer.decode(output_ids[0], skip_special_tokens=True)


def generate_recipe_image(image_pipe, recipe_title, recipe_ingredients):
    prompt = f"A high-quality, realistic photo of a dish called '{recipe_title.lower()}', made using {', '.join(recipe_ingredients)}. The dish is beautifully plated, garnished if appropriate, and photographed in natural lighting on a rustic table. Food styling is elegant, and the dish looks appetizing and ready to eat."
    seed = 42
    generator = torch.Generator(device="cuda").manual_seed(seed)

    image = image_pipe(prompt=prompt, num_inference_steps=1, guidance_scale=0.0, generator=generator).images[0]
    
    return image


def generate_ingredients_from_image(model, processor, image, max_new_tokens=1024, device="cuda"):
    system_message = """You are a Vision Language Model specialized in recognizing ingredients from prepared dishes images.
    Your task is to analyze the provided image and respond **ONLY** with a list of ingredients.
    Avoid any additional explanations, descriptions, or quantities.
    """

    query = "List only the distinct ingredients detected in this dish, formatted as a JSON list."

    conversation = [
        {"role": "system", "content": system_message},  # System instruction
        {"role": "user", "content": [{"type": "image", "image": image}]},  # Image input
        {"role": "user", "content": query}  # Query for ingredients
    ]

    image_inputs, _ = process_vision_info(conversation)

    formatted_text = processor.apply_chat_template(
        conversation,
        tokenize=False,
        add_generation_prompt=True
    )

    model_inputs = processor(
        text=[formatted_text],
        images=image_inputs,
        return_tensors="pt",
    ).to(device)

    generated_ids = model.generate(**model_inputs, max_new_tokens=max_new_tokens)

    trimmed_generated_ids = [
        out_ids[len(in_ids):] for in_ids, out_ids in zip(model_inputs.input_ids, generated_ids)
    ]

    output_text = processor.batch_decode(
        trimmed_generated_ids,
        skip_special_tokens=True,
        clean_up_tokenization_spaces=False
    )[0]

    try:
        ingredients_list = json.loads(output_text)
    except json.JSONDecodeError:
        ingredients_list = output_text

    return ingredients_list
