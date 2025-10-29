"""
LLM Configuration Utility

This module provides a vendor-independent way to load LLMs based on environment configuration.
Simply call get_llm() to get a configured model that works with all course materials.

Supported providers:
- OpenAI (gpt-4o-mini, gpt-4o, etc.)
- Anthropic (claude-3-5-sonnet, claude-3-haiku, etc.)
- Google (gemini-1.5-pro, gemini-1.5-flash, etc.)
- Ollama (llama3.2, mistral, etc. - runs locally)
- Groq (llama-3.1-70b-versatile, mixtral-8x7b, etc.)

Usage:
    from llm_config import get_llm

    llm = get_llm()  # Uses env configuration
    response = llm.invoke("Hello!")
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def get_llm(
    provider: Optional[str] = None,
    model_name: Optional[str] = None,
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
    **kwargs
):
    """
    Get a configured LLM based on environment variables or parameters.

    Args:
        provider: LLM provider (openai, anthropic, google, ollama, groq).
                 If None, reads from LLM_PROVIDER env var.
        model_name: Specific model to use. If None, reads from MODEL_NAME env var.
        temperature: Sampling temperature (0-1). If None, reads from env or uses 0.7.
        max_tokens: Maximum tokens in response. If None, reads from env or uses 2000.
        **kwargs: Additional provider-specific parameters.

    Returns:
        Configured LLM instance (ChatOpenAI, ChatAnthropic, etc.)

    Raises:
        ValueError: If provider is unsupported or required API key is missing.

    Examples:
        # Use environment configuration
        llm = get_llm()

        # Override specific parameters
        llm = get_llm(temperature=0.1)

        # Use a specific provider
        llm = get_llm(provider="anthropic", model_name="claude-3-5-sonnet-20241022")
    """

    # Get configuration from environment or parameters
    provider = provider or os.getenv("LLM_PROVIDER", "openai").lower()
    model_name = model_name or os.getenv("MODEL_NAME")
    temperature = temperature if temperature is not None else float(os.getenv("TEMPERATURE", "0.7"))
    max_tokens = max_tokens if max_tokens is not None else int(os.getenv("MAX_TOKENS", "2000"))

    # Default model names for each provider
    default_models = {
        "openai": "gpt-4o-mini",
        "anthropic": "claude-3-5-haiku-20241022",
        "google": "gemini-1.5-flash",
        "ollama": "llama3.2",
        "groq": "llama-3.1-70b-versatile"
    }

    if not model_name and provider in default_models:
        model_name = default_models[provider]
        print(f"[INFO] No MODEL_NAME specified, using default: {model_name}")

    # Initialize the appropriate LLM
    if provider == "openai":
        return _get_openai_llm(model_name, temperature, max_tokens, **kwargs)
    elif provider == "anthropic":
        return _get_anthropic_llm(model_name, temperature, max_tokens, **kwargs)
    elif provider == "google":
        return _get_google_llm(model_name, temperature, max_tokens, **kwargs)
    elif provider == "ollama":
        return _get_ollama_llm(model_name, temperature, **kwargs)
    elif provider == "groq":
        return _get_groq_llm(model_name, temperature, max_tokens, **kwargs)
    else:
        raise ValueError(
            f"Unsupported LLM provider: {provider}. "
            f"Supported providers: openai, anthropic, google, ollama, groq"
        )


def _get_openai_llm(model_name, temperature, max_tokens, **kwargs):
    """Initialize OpenAI LLM."""
    try:
        from langchain_openai import ChatOpenAI
    except ImportError:
        raise ImportError(
            "langchain-openai not installed. Run: pip install langchain-openai"
        )

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY not found in environment. "
            "Get your key from: https://platform.openai.com/api-keys"
        )

    print(f"[OK] Loaded OpenAI model: {model_name}")
    return ChatOpenAI(
        model=model_name,
        temperature=temperature,
        max_tokens=max_tokens,
        **kwargs
    )


def _get_anthropic_llm(model_name, temperature, max_tokens, **kwargs):
    """Initialize Anthropic Claude LLM."""
    try:
        from langchain_anthropic import ChatAnthropic
    except ImportError:
        raise ImportError(
            "langchain-anthropic not installed. Run: pip install langchain-anthropic"
        )

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError(
            "ANTHROPIC_API_KEY not found in environment. "
            "Get your key from: https://console.anthropic.com/"
        )

    print(f"[OK] Loaded Anthropic model: {model_name}")
    return ChatAnthropic(
        model=model_name,
        temperature=temperature,
        max_tokens=max_tokens,
        **kwargs
    )


def _get_google_llm(model_name, temperature, max_tokens, **kwargs):
    """Initialize Google Gemini LLM."""
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
    except ImportError:
        raise ImportError(
            "langchain-google-genai not installed. Run: pip install langchain-google-genai"
        )

    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY not found in environment. "
            "Get your key from: https://makersuite.google.com/app/apikey"
        )

    print(f"[OK] Loaded Google model: {model_name}")
    return ChatGoogleGenerativeAI(
        model=model_name,
        temperature=temperature,
        max_output_tokens=max_tokens,
        google_api_key=api_key,
        **kwargs
    )


def _get_ollama_llm(model_name, temperature, **kwargs):
    """Initialize Ollama (local) LLM."""
    try:
        from langchain_ollama import ChatOllama
    except ImportError:
        raise ImportError(
            "langchain-ollama not installed. Run: pip install langchain-ollama"
        )

    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

    print(f"[OK] Loaded Ollama model: {model_name} (local)")
    print(f"  Make sure Ollama is running and model is pulled: ollama pull {model_name}")

    return ChatOllama(
        model=model_name,
        temperature=temperature,
        base_url=base_url,
        **kwargs
    )


def _get_groq_llm(model_name, temperature, max_tokens, **kwargs):
    """Initialize Groq LLM."""
    try:
        from langchain_groq import ChatGroq
    except ImportError:
        raise ImportError(
            "langchain-groq not installed. Run: pip install langchain-groq"
        )

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError(
            "GROQ_API_KEY not found in environment. "
            "Get your key from: https://console.groq.com/"
        )

    print(f"[OK] Loaded Groq model: {model_name}")
    return ChatGroq(
        model=model_name,
        temperature=temperature,
        max_tokens=max_tokens,
        groq_api_key=api_key,
        **kwargs
    )


def print_provider_info():
    """Print information about available providers and current configuration."""
    provider = os.getenv("LLM_PROVIDER", "openai")
    model = os.getenv("MODEL_NAME", "not set")

    print("=" * 60)
    print("LLM Configuration")
    print("=" * 60)
    print(f"Provider: {provider}")
    print(f"Model: {model}")
    print(f"Temperature: {os.getenv('TEMPERATURE', '0.7')}")
    print(f"Max Tokens: {os.getenv('MAX_TOKENS', '2000')}")
    print("=" * 60)
    print("\nSupported Providers:")
    print("  - openai: GPT-4, GPT-3.5, etc. (paid)")
    print("  - anthropic: Claude 3.5 Sonnet, Haiku, etc. (paid)")
    print("  - google: Gemini 1.5 Pro, Flash, etc. (free tier available)")
    print("  - ollama: Llama, Mistral, etc. (100% local & free)")
    print("  - groq: Fast inference (free tier available)")
    print("\nTo change provider, update your .env file:")
    print("  LLM_PROVIDER=your_preferred_provider")
    print("  MODEL_NAME=your_preferred_model")
    print("=" * 60)


if __name__ == "__main__":
    # Test the configuration
    print_provider_info()

    print("\nTesting LLM initialization...")
    try:
        llm = get_llm()
        print("[OK] LLM initialized successfully!")
        print(f"  Type: {type(llm).__name__}")

        # Test a simple invocation
        print("\nTesting simple invocation...")
        response = llm.invoke("Say 'Hello from LangChain!' in one sentence.")
        print(f"[OK] Response: {response.content}")

    except Exception as e:
        print(f"[ERROR] {e}")
        print("\nTroubleshooting:")
        print("  1. Check your .env file has correct LLM_PROVIDER and API key")
        print("  2. For Ollama, ensure it's running: ollama serve")
        print("  3. Verify the model name is correct for your provider")
