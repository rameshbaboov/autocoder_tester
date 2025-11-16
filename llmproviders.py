import os, requests, json

def chat_once(cfg, messages):
    prov = cfg["provider"]["name"]
    if prov == "ollama":
        model = cfg["provider"]["model"]
        return ollama_chat(model, messages, timeout=cfg["timeouts"]["llm"])
    elif prov == "openai":
        # Lazy import so env without openai still runs on Ollama
        from openai import OpenAI
        client = OpenAI()
        model = cfg["provider"]["model"]
        resp = client.chat.completions.create(model=model, messages=messages, temperature=cfg["generation"]["temperature"])
        return resp.choices[0].message.content
    else:
        raise ValueError(f"Unknown provider {prov}")

def ollama_chat(model, messages, timeout=600, base_url="http://localhost:11434"):
    payload = {"model": model, "messages": messages, "stream": False}
    r = requests.post(f"{base_url}/api/chat", json=payload, timeout=timeout)
    r.raise_for_status()
    data = r.json()
    # Ollama returns {"message":{"role":"assistant","content":"..."}}
    return data["message"]["content"]
