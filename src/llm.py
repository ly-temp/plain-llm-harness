import os
from openai import OpenAI

PROVIDERS = list(
    zip(
        os.environ["AI_API_KEY"].split(","),
        os.environ["AI_API_URL"].split(","),
        os.environ["AI_API_MODEL"].split(","),
    )
)

def inference(messages):
    print(messages)
    failures = []
    for provider_number, (api_key, base_url, model) in enumerate(PROVIDERS, start=1):
        try:
            response = OpenAI(api_key=api_key, base_url=base_url).chat.completions.create(
                model=model,
                messages=messages,
                stream=False,
            )
            content = response.choices[0].message.content
            if not isinstance(content, str) or not content.strip():
                failures.append(f"provider {provider_number} returned no text content")
                continue
            return content
        except Exception as exc:
            failures.append(f"provider {provider_number} ({type(exc).__name__}): {exc}")

    raise RuntimeError("All configured AI providers failed: " + "; ".join(failures))


if __name__ == "__main__":
    print(
        inference(
            [{"role": "user", "content": "Explain LLM in one sentence."}]
        )
    )