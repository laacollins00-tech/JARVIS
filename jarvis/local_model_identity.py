"""Authoritative code-side identity for the explicitly selected local model.

Separate from policy and Ollama transport to prevent circular imports.
Model weights and the exact digest remain pinned in root local_model.json.
Changing model-processing identity changes eligible synthetic policy scope;
it must not silently expand existing durable grants.
"""

MODEL = "gemma4:e4b-it-q4_K_M"
PROCESSING = "local-ollama-gemma4-e4b-q4"
CONTEXT_TOKENS = 4096
