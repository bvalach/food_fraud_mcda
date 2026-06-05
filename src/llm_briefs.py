from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
from urllib import request


PROMPT_RULES = """You are generating a food fraud vulnerability brief from structured synthetic data.

Rules:
- Do not accuse any supplier of fraud.
- Do not infer facts not present in the input.
- State that the assessment is based on synthetic data.
- Explain the TOPSIS ranking position.
- Explain which drivers are causal according to DEMATEL.
- Distinguish vulnerability signals from evidence of fraud.
- Recommend verification actions, not punitive actions.
- Write a useful executive brief with 4 short markdown sections.
- Keep the brief between 180 and 300 words.
"""


@dataclass(frozen=True)
class BriefResult:
    text: str
    provider: str
    model: str
    used_fallback: bool
    error: str | None = None


def generate_ai_brief(card: dict, env_path: str | Path = ".env") -> str:
    return generate_ai_brief_with_metadata(card, env_path=env_path).text


def generate_ai_brief_with_metadata(card: dict, env_path: str | Path = ".env") -> BriefResult:
    _load_env_file(env_path)
    provider = os.getenv("LLM_PROVIDER", "fallback").strip().lower()
    model = _configured_model(provider)
    if provider == "openrouter" and os.getenv("OPENROUTER_API_KEY"):
        try:
            return BriefResult(_openrouter_brief(card), provider, model, used_fallback=False)
        except Exception as exc:
            return BriefResult(deterministic_brief(card), provider, model, used_fallback=True, error=str(exc))
    if provider == "ollama":
        try:
            return BriefResult(_ollama_brief(card), provider, model, used_fallback=False)
        except Exception as exc:
            return BriefResult(deterministic_brief(card), provider, model, used_fallback=True, error=str(exc))
    return BriefResult(deterministic_brief(card), provider or "fallback", model, used_fallback=True)


def generate_ai_briefs(cards: list[dict], env_path: str | Path = ".env") -> list[str]:
    return [generate_ai_brief(card, env_path=env_path) for card in cards]


def deterministic_brief(card: dict) -> str:
    drivers = card["top_vulnerability_drivers"]
    driver_lines = "\n".join(
        f"- **{driver['criterion']}**: score `{driver['score']:.2f}`, DEMATEL role `{driver['dematel_role']}`, "
        f"weighted contribution `{driver['driver_contribution']:.3f}`."
        for driver in drivers
    )
    actions = "\n".join(f"- {action}" for action in card["recommended_verification_actions"])
    causal_drivers = [driver["criterion"] for driver in drivers if driver["dematel_role"] == "cause"]
    effect_drivers = [driver["criterion"] for driver in drivers if driver["dematel_role"] == "effect"]
    causal_sentence = (
        f"The causal driver among the top signals is {', '.join(causal_drivers)}."
        if causal_drivers
        else "The top signals are mostly observed effects rather than upstream causal drivers."
    )
    effect_sentence = (
        f"Observed effect signals are {', '.join(effect_drivers)}."
        if effect_drivers
        else "No top driver is classified as an observed effect signal."
    )
    return (
        f"### Executive synthetic brief\n\n"
        f"**{card['supplier_name']} / {card['ingredient_name']}** ranks **#{card['ranking_position']}** within "
        f"`{card['ranking_scope']}`. Its TOPSIS vulnerability index is "
        f"`{card['food_fraud_vulnerability_index']:.2f}`, with `{card['confidence_level']}` data-confidence coverage. "
        f"This means the pair is closer to the synthetic high-vulnerability ideal than lower-ranked pairs; it does "
        f"not mean fraud has occurred.\n\n"
        f"### Main drivers\n\n"
        f"{driver_lines}\n\n"
        f"### DEMATEL interpretation\n\n"
        f"{causal_sentence} {effect_sentence} In practical terms, causal drivers should be reviewed as possible "
        f"structural sources of vulnerability, while effect signals should be treated as symptoms to verify through "
        f"records, testing and traceability checks.\n\n"
        f"### Verification plan\n\n"
        f"{actions}\n\n"
        f"**Boundary:** {card['disclaimer']}"
    )


def _openrouter_brief(card: dict) -> str:
    base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1").rstrip("/")
    model = _required_env("OPENROUTER_MODEL")
    payload = {
        "model": model,
        "temperature": float(os.getenv("LLM_TEMPERATURE", "0.2")),
        "max_tokens": int(os.getenv("LLM_MAX_TOKENS", "300")),
        "messages": [
            {"role": "system", "content": PROMPT_RULES},
            {"role": "user", "content": json.dumps(card, ensure_ascii=True)},
        ],
    }
    response = _post_json(
        f"{base_url}/chat/completions",
        payload,
        headers={"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"},
    )
    return response["choices"][0]["message"]["content"].strip()


def _ollama_brief(card: dict) -> str:
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    model = _required_env("OLLAMA_MODEL")
    response = _post_json(
        f"{base_url}/api/generate",
        {
            "model": model,
            "prompt": f"{PROMPT_RULES}\n\nStructured card:\n{json.dumps(card, ensure_ascii=True)}",
            "stream": False,
            "think": False,
            "options": {
                "temperature": float(os.getenv("LLM_TEMPERATURE", "0.2")),
                "num_predict": int(os.getenv("LLM_MAX_TOKENS", "300")),
            },
        },
    )
    return response.get("response", "").strip() or deterministic_brief(card)


def _post_json(url: str, payload: dict, headers: dict | None = None) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json", **(headers or {})},
        method="POST",
    )
    timeout = int(os.getenv("LLM_TIMEOUT_SECONDS", "120"))
    with request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def _load_env_file(path: str | Path) -> None:
    env_path = Path(path)
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        os.environ[key.strip()] = value.strip()


def _configured_model(provider: str) -> str:
    if provider == "openrouter":
        return os.getenv("OPENROUTER_MODEL", "missing OPENROUTER_MODEL")
    if provider == "ollama":
        return os.getenv("OLLAMA_MODEL", "missing OLLAMA_MODEL")
    return "deterministic"


def _required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value
