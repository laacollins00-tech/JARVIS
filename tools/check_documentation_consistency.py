"""Check current status independently of explicitly preserved dated history."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent


def check():
    errors = []
    current = {}
    for name in ('README.md','PROJECT_STATUS.md','BUILD_ORDER.md','docs/REPOSITORY_LAYOUT.md','docs/SETUP.md'):
        text = (ROOT / name).read_text(encoding='utf-8')
        text = text.split('## Historical report',1)[0].split('## Historical build checklist',1)[0]
        current[name] = text
        if 'C:\\Users\\dakur\\Documents\\GitHub\\JARVIS' not in text:
            errors.append(name + ': canonical checkout missing')
        for stale in ('HEAD` is unborn','No GitHub remote is configured','Migration validation is pending',
                      'Migration validation must pass','all project files remain untracked'):
            if stale in text: errors.append(name + ': stale current claim')
    status = json.loads((ROOT/'project_status.json').read_text(encoding='utf-8'))
    if status['schema_version'] != 1 or 'Semantic Response Contract v1' not in status['current']:
        errors.append('dashboard milestone inconsistent')
    if 'Historical' not in status['tests']['notice']:
        errors.append('historical tests not labelled')
    milestones = ('Repository baseline repair.', 'Semantic Response Contract v1.',
                  'Model bake-off v3.', 'Production inference integration and qualification.',
                  'Section 10 personality development.')
    positions = [current['PROJECT_STATUS.md'].find(s) for s in milestones]
    if -1 in positions or positions != sorted(positions): errors.append('development sequence inconsistent')
    return {'state':'PASS' if not errors else 'FAIL','errors':errors}


if __name__ == '__main__':
    result = check()
    print(json.dumps(result,indent=2))
    sys.exit(0 if result['state'] == 'PASS' else 1)
