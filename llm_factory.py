# -*- coding: utf-8 -*-
"""
llm_factory.py — Fabrique de LLM provider-agnostic pour les agents LangChain.

On change de backend en UNE variable d'env (LLM_PROVIDER) sans toucher au
code des agents. Backend par défaut : Groq (gratuit, Llama 3.3 70B, rapide).

Clés gratuites :
  - Groq    : https://console.groq.com  -> GROQ_API_KEY
  - Mistral : https://console.mistral.ai -> MISTRAL_API_KEY  (modèle FR)
  - Google  : https://aistudio.google.com -> GOOGLE_API_KEY
Mettre la clé dans un fichier .env (voir .env.example).
"""
import os

from dotenv import load_dotenv

load_dotenv()

# Modèles par défaut (éditables) -------------------------------------------------
MODELS = {
    "groq": "llama-3.3-70b-versatile",
    "mistral": "mistral-large-latest",
    "google": "gemini-2.0-flash",
    "ollama": "llama3.1",
    "openai": "gpt-4o-mini",
    "anthropic": "claude-haiku-4-5-20251001",
}
KEY_ENV = {
    "groq": "GROQ_API_KEY", "mistral": "MISTRAL_API_KEY",
    "google": "GOOGLE_API_KEY", "openai": "OPENAI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
}


def _require_key(provider):
    env = KEY_ENV.get(provider)
    if env and not os.environ.get(env):
        raise RuntimeError(
            f"\n❌ Clé manquante pour '{provider}'. Étapes :\n"
            f"   1. Crée une clé gratuite ({_console(provider)})\n"
            f"   2. Copie .env.example -> .env et renseigne {env}=...\n"
            f"   (ou : setx {env} \"ta_cle\" puis relance le terminal)\n")


def _console(p):
    return {"groq": "console.groq.com", "mistral": "console.mistral.ai",
            "google": "aistudio.google.com"}.get(p, "le portail du fournisseur")


def get_llm(provider=None, temperature=0.0, **kw):
    """Renvoie un chat model LangChain selon LLM_PROVIDER (déf. 'groq')."""
    provider = (provider or os.environ.get("LLM_PROVIDER", "groq")).lower()
    model = os.environ.get("LLM_MODEL", MODELS.get(provider))
    _require_key(provider)

    if provider == "groq":
        from langchain_groq import ChatGroq
        return ChatGroq(model=model, temperature=temperature, **kw)
    if provider == "mistral":
        from langchain_mistralai import ChatMistralAI
        return ChatMistralAI(model=model, temperature=temperature, **kw)
    if provider == "google":
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(model=model, temperature=temperature, **kw)
    if provider == "ollama":
        from langchain_ollama import ChatOllama
        return ChatOllama(model=model, temperature=temperature, **kw)
    if provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=model, temperature=temperature, **kw)
    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(model=model, temperature=temperature, **kw)
    raise ValueError(f"Provider inconnu : {provider}")


if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    p = os.environ.get("LLM_PROVIDER", "groq")
    print(f"Provider={p} | modèle={MODELS.get(p)} | "
          f"clé={'✓' if os.environ.get(KEY_ENV.get(p,''),'') else '✗ (voir .env)'}")
