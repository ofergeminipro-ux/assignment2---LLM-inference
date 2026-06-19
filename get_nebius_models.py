import os
from openai import OpenAI

from dotenv import load_dotenv


current_dir = os.path.dirname(os.path.abspath(__file__))
dotenv_path = os.path.join(current_dir, '.env')
load_dotenv(dotenv_path)

# אתחול הקליינט עם כתובת ה-API של Nebius
client = OpenAI(
    base_url="https://api.studio.nebius.ai/v1/",
    api_key=os.environ.get("NEBIUS_API_KEY") # ודא שהמפתח מוגדר במשתני הסביבה
)

def list_nebius_models():
    # שליפת המידע מה-API
    response = client.models.list()
    
    # חילוץ מזהי המודלים (השמות שלהם) לתוך רשימה
    model_names = [model.id for model in response.data]
    
    # הדפסת התוצאות
    print(f"Total models available: {len(model_names)}\n")
    for name in sorted(model_names):
        print(f"- {name}")

if __name__ == "__main__":
    list_nebius_models()