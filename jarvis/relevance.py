"""Conservative literal context selection; no claim of semantic completeness."""
import re
from .contracts import canonical
from .policy import digest

STOP = frozenset('the and that this what when where who why how does did can could would should with from for are was were have has had your you its our about please briefly answer current synthetic example test fictional context tell named name'.split())


def select_context(base, prompt):
    terms = {t for t in re.findall(r'[a-z0-9]+', prompt.lower()) if len(t)>2 and t not in STOP}
    records = []
    for record in base.get('synthetic_memory', []):
        words = set(re.findall(r'[a-z0-9]+', record['content'].lower()))
        if terms & words:
            records.append(record)
    project_terms = {'jarvis','project','build','milestone','progress','status','capabilities'}
    selected = {'synthetic_memory':records,
                'context_revision':digest(canonical(base)),
                'coverage':'Literal relevance filter; omitted context is not evidence of absence. Ask explicitly for project or memory details when needed.'}
    if terms & project_terms:
        selected['project'] = base.get('project', {})
    personal=[];used=0
    for record in base.get('personal_memory',[]):
        words=set(re.findall(r'[a-z0-9]+',(record['scope']+' '+record['content']).lower()))
        size=len(canonical(record).encode('utf-8'))
        if terms & words and len(personal)<5 and used+size<=4000:
            personal.append(record);used+=size
    if personal:selected['personal_memory']=personal
    return selected
