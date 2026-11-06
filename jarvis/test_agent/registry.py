"""Explicitly wired, versioned test plugins; issue data cannot import modules."""
from dataclasses import dataclass
from typing import Callable

from . import tests_builtin


@dataclass(frozen=True)
class TestSpec:
    identifier: str
    description: str
    run: Callable
    maximum_seconds: int
    touches_model: bool = False


# Adding a test requires a reviewed source change and regression tests.
# Never import a module name, URL, script, path or command from a GitHub issue.
SPECS = {
    "environment_health": TestSpec(
        "environment_health",
        "Read-only local model availability and system memory snapshot",
        tests_builtin.environment_health, 30),
    "memory_breakdown": TestSpec(
        "memory_breakdown",
        "Read-only categorized Ollama, Python, Edge and other process memory",
        tests_builtin.memory_breakdown, 60),
    "model_residency": TestSpec(
        "model_residency",
        "Three synthetic model generations separated by eight idle minutes",
        tests_builtin.model_residency, 1200, True),
}


def get(test_id):
    return SPECS[test_id]
