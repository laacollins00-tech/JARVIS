"""Bounded CSV column summaries; numeric cells are parsed, never evaluated."""
import csv
import io
from decimal import Decimal, InvalidOperation, localcontext

from .policy import check
from .evidence import text


class Datasets:
    def __init__(self, documents):
        self.documents = documents
        self.artifacts = documents.artifacts

    def summarize(self, identity, column, unit):
        document = self.documents.result(identity)
        text(column, 100, 'dataset_column'); text(unit, 100, 'dataset_unit')
        try:
            rows = list(csv.reader(io.StringIO(document['content']), strict=True))
        except csv.Error:
            check(False, 'dataset_csv_invalid')
        check(2 <= len(rows) <= 201 and 1 <= len(rows[0]) <= 20, 'dataset_shape')
        headers = rows[0]
        check(len(set(headers)) == len(headers) and all(headers) and column in headers, 'dataset_header')
        check(all(len(row) == len(headers) for row in rows[1:]), 'dataset_ragged_rows')
        index = headers.index(column); values = []; missing = []; invalid = []
        for number, row in enumerate(rows[1:], 2):
            cell = row[index].strip()
            if not cell:
                missing.append(number); continue
            try:
                check(len(cell) <= 40, 'dataset_numeric_limit')
                value = Decimal(cell)
                if not value.is_finite() or abs(value) > Decimal('1e20') or (value and abs(value) < Decimal('1e-20')):
                    raise InvalidOperation()
                values.append(value)
            except (InvalidOperation, ValueError):
                invalid.append(number)
        with localcontext() as context:
            context.prec = 50
            total = sum(values, Decimal(0))
            mean = total / len(values) if values else None
        return {'document': identity, 'sha256': document['sha256'], 'column': column, 'unit': unit,
                'data_rows': len(rows)-1, 'numeric_rows': len(values), 'missing_rows': missing, 'invalid_rows': invalid,
                'sum': str(total) if values else None, 'mean': str(mean) if mean is not None else None,
                'minimum': str(min(values)) if values else None, 'maximum': str(max(values)) if values else None,
                'method': 'Decimal arithmetic on finite numeric cells only; mean rounded to 50 significant digits.',
                'coverage': 'No row filters. Missing/invalid cells excluded. Units supplied by operator, not inferred or converted. No population inference.'}

    def preview(self, identity, column, unit):
        import json
        result = self.summarize(identity, column, unit)
        guard = {'id': identity, 'sha256': result['sha256']}
        plan = self.artifacts.preview('dataset-summary', 'JARVIS CSV summary\n'+json.dumps(result, indent=2, ensure_ascii=False))
        with self.artifacts.policy.transaction():
            self.artifacts._sources_current({'document_guard': guard})
            stored = self.artifacts._load(plan['id']); stored['document_guard'] = guard
            self.artifacts.policy._put('artifact_plan', plan['id'], stored)
        return self.artifacts.public(stored)
