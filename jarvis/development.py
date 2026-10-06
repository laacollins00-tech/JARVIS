"""Read-only Python syntax and text-diff review on selected local snapshots."""
import ast
import difflib
import json

from .policy import check


class Development:
    def __init__(self, documents):
        self.documents, self.artifacts = documents, documents.artifacts

    def inspect_python(self, identity):
        doc = self.documents.result(identity)
        result = {'source': identity, 'sha256': doc['sha256'], 'title': doc['title'],
                  'executed': False, 'scope': 'Python parsing and structural inventory only. No imports, tests, dependencies or security audit performed.'}
        try:
            tree = ast.parse(doc['content'], filename='<selected snapshot>')
            # compile to a code object for placement checks, without executing it.
            compile(tree, '<selected snapshot>', 'exec')
            result.update(syntax='valid', functions=[{'name': n.name, 'line': n.lineno}
                          for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef,ast.AsyncFunctionDef))][:30],
                          classes=[{'name': n.name, 'line': n.lineno} for n in ast.walk(tree) if isinstance(n, ast.ClassDef)][:30],
                          notice='At most 30 function and 30 class locations. Valid syntax does not establish correctness.')
        except SyntaxError as exc:
            result.update(syntax='invalid', line=exc.lineno, column=exc.offset, message=exc.msg)
        except (ValueError, RecursionError, MemoryError):
            result.update(syntax='unavailable', message='Parser limits reached; no code executed.')
        return result

    def preview_python(self, identity):
        result = self.inspect_python(identity)
        return self._preview('python-inspection', json.dumps(result,indent=2,ensure_ascii=False),
                             [{'id':identity,'sha256':result['sha256']}])

    def preview_diff(self, first, second):
        check(first != second, 'development_distinct_sources')
        left, right = self.documents.result(first), self.documents.result(second)
        diff = '\n'.join(difflib.unified_diff(left['content'].splitlines(), right['content'].splitlines(),
                                            fromfile=left['id'], tofile=right['id'], lineterm=''))
        truncated = len(diff.encode('utf-8')) > 6000
        diff = diff.encode('utf-8')[:6000].decode('utf-8', errors='ignore')
        content = '\n'.join(['JARVIS snapshot diff', 'Original: '+left['title'], 'Updated: '+right['title'],
                             'Read-only line comparison. No patch applied, no tests run.',
                             'TRUNCATED at 6000 bytes; inspect original snapshots.' if truncated else 'Complete diff for these two snapshots.',
                             '', diff or 'No line-level differences.'])
        return self._preview('snapshot-diff',content,[{'id':d['id'],'sha256':d['sha256']} for d in (left,right)])

    def _preview(self, name, content, guards):
        plan = self.artifacts.preview(name, content)
        with self.artifacts.policy.transaction():
            self.artifacts._sources_current({'document_guards':guards})
            stored = self.artifacts._load(plan['id']);stored['document_guards']=guards
            self.artifacts.policy._put('artifact_plan',plan['id'],stored)
        return self.artifacts.public(stored)
