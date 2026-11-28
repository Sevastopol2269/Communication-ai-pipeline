import requests

LLAMA_URL = "http://127.0.0.1:8080/completion"

def run_llm(prompt: str) -> str:
    payload = {
        "prompt": prompt,
        "n_predict": 256,
        "temperature": 0.2,
        "stop": ["</s>"]
    }

    response = requests.post(LLAMA_URL, json=payload, timeout=120)
    response.raise_for_status()

    data = response.json()

    if "content" in data:
        return data["content"]
    if "choices" in data:
        return data["choices"][0]["text"]

    return str(data)
