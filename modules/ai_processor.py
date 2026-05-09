import os
import openai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

def ask_gpt(prompt: str, instruction: str, logs: list[str]) -> str:
    logs.append("🧠 Виклик GPT...")
    try:
        client = openai.OpenAI(api_key=api_key)
        
        messages = [
            {"role": "system", "content": instruction},
            {"role": "user", "content": prompt}
        ]
        
        response = client.chat.completions.create(
            model="o4-mini-2025-04-16",
            messages=messages,
            temperature=1
        )
        
        result = response.choices[0].message.content
        if not result:
            raise ValueError("GPT повернув порожній результат!")
        
        logs.append("✅ Відповідь GPT отримана")

        return result.strip()
    
    except Exception as e:
        logs.append(f"❌ Помилка GPT: {e}")
        return None
