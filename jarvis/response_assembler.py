from .semantic_response_contract import build_plan, contract_from_run, render


class ResponseAssembler:
    def assemble(self, run):
        rendered = render(build_plan(contract_from_run(run)))
        common = {'answer': rendered.text, 'run_id': run.id, 'state': run.state.value,
                  'semantic_response': rendered.metadata()}
        if run.state.value == 'COMPLETED':
            return {**common, 'results': run.results, 'receipts': run.receipts}
        return {**common, 'errors': ['The operation did not establish verified completion.' for _ in run.errors],
                'uncertain_effects': run.uncertain_effects}
