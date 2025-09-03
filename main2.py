from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from scipy.special import softmax
import torch

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_PATH = "./roberta_finetuned_twitter"
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)
model.to(device)
model.eval()


class TextRequest(BaseModel):
    text: str


@app.post("/predict")
async def predict_sentiment(req: TextRequest):
    inputs = tokenizer(req.text, return_tensors='pt', truncation=True, padding='max_length', max_length=512).to(device)

    with torch.no_grad():
        outputs = model(**inputs)
        scores = outputs.logits[0].cpu().numpy()
        probs = softmax(scores)

    result = {
        "negative": probs[0].item(),
        "neutral": probs[1].item(),
        "positive": probs[2].item(),
        "label": ["Negative", "Neutral", "Positive"][probs.argmax()]
    }

    return result
