from __future__ import annotations

from .context_budget import ContextBudget
from .context_provenance import ProvenanceLedger
from .context_ranker import ContextRanker
from .context_records import ContextBundle


class MatureContextAssembler:
    """Rank and bound records produced after existing governance filters."""

    def __init__(self, base_assembler, ranker=None, budget=None, provenance=None):
        self.base = base_assembler
        self.ranker = ranker or ContextRanker()
        self.budget = budget or ContextBudget()
        self.provenance = provenance or ProvenanceLedger()

    def assemble(self, request, records, active_project=None, active_workflow=None, resolved_reference=None):
        ranked = self.ranker.rank(records, active_project=active_project)
        selected = self.budget.select(ranked)
        for record in selected:
            self.provenance.record(record)
        usage = self.budget.public()
        return ContextBundle(
            getattr(request, "id", "unknown"),
            selected,
            self.budget.max_chars,
            self.budget.max_token_equivalent,
            active_project,
            active_workflow,
            usage["characters"],
            usage["token_equivalent"],
            usage["omitted_records"],
            resolved_reference,
        )

    def public(self):
        return {"budget": self.budget.public(), "provenance": self.provenance.summary()}
