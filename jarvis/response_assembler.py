class ResponseAssembler:
    def assemble(self,run):
        if run.state.value=='COMPLETED':return {'answer':'Request completed from verified JARVIS results.','run_id':run.id,'results':run.results,'receipts':run.receipts,'state':run.state.value}
        return {'answer':'JARVIS could not establish a verified completion. Inspect the run state before retrying consequential work.','run_id':run.id,'state':run.state.value,'errors':[str(x) for x in run.errors],'uncertain_effects':run.uncertain_effects}

