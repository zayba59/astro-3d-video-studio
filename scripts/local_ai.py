"""Local content generation adapter; requires a running Ollama instance."""
import argparse
import json
import os
import urllib.request

def generate(brief):
    base = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
    model = os.environ.get("OLLAMA_MODEL", "qwen2.5:3b")
    payload = {"model": model, "stream": False, "format": "json",
               "prompt": "Return JSON with Turkish narration and a six-scene 3D storyboard. Use non-certain astrology language. Do not publish or execute commands. Brief: " + brief}
    req = urllib.request.Request(base.rstrip("/") + "/api/generate",
                                 data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as response:
        result = json.load(response)
    return json.loads(result["response"])

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("brief")
    args = parser.parse_args()
    print(json.dumps(generate(args.brief), ensure_ascii=False, indent=2))
