from fastapi import FastAPI
from pydantic import BaseModel
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_NAME = "Qwen/Qwen2.5-0.5B-Instruct"

app = FastAPI()

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForCausalLM.from_pretrained(
    MODEL_NAME,
    torch_dtype=torch.float32,
    low_cpu_mem_usage=True,
)


class ChatRequest(BaseModel):
    prompt: str
    max_new_tokens: int = 150


@app.get("/")
def home():
    return {"status": "running", "model": MODEL_NAME}


@app.post("/chat")
def chat(req: ChatRequest):
    messages = [
        {
            "role": "system",
            "content": "You are a helpful coding and multilingual assistant.",
        },
        {"role": "user", "content": req.prompt},
    ]
    text = tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True
    )
    inputs = tokenizer([text], return_tensors="pt")

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=req.max_new_tokens,
            do_sample=True,
            temperature=0.7,
        )

    generated_ids = outputs[0][inputs["input_ids"].shape[1] :]
    reply = tokenizer.decode(generated_ids, skip_special_tokens=True)
    return {"reply": reply}
