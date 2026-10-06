"""Strict API contracts for local project and creative workflows."""


def dispatch(app, data, cancelled=lambda:False):
    routes = {
        'synthesis_generate': (lambda *args:app.synthesis.generate(*args,cancelled=cancelled), ('id','revision')),
        'synthesis_view': (app.synthesis.view, ('id',)),
        'synthesis_inventory': (app.synthesis.inventory, ()),
        'synthesis_review': (app.synthesis.review, ('id','answer','citations','uncertainties','note')),
        'synthesis_preview': (app.synthesis.preview, ('id',)),
        'literature_status': (app.literature.status, ()),
        'literature_configure': (app.literature.configure, ('enabled',)),
        'literature_preview': (app.literature.preview, ('query',)),
        'literature_fetch': (app.literature.fetch, ('id',)),
        'literature_result': (app.literature.result, ('id',)),
        'literature_report': (app.literature.report, ('id',)),
        'python_preview': (app.development.preview_python, ('id',)),
        'diff_preview': (app.development.preview_diff, ('first','second')),
        'projects': (app.projects.inventory, ()),
        'project_export': (app.project_transfer.export, ('id',)),
        'project_import': (app.project_transfer.import_copy, ('content',)),
        'project_create': (app.projects.create, ('title','objective')),
        'project_view': (app.projects.view, ('id',)),
        'project_add': (app.projects.add, ('id','revision','title','due','depends_on')),
        'project_update': (app.projects.update, ('id','revision','task_id','state','evidence')),
        'project_edit': (app.projects.edit, ('id','revision','task_id','title','due','depends_on')),
        'project_preview': (app.projects.preview, ('id',)),
        'stories': (app.writing.inventory, ()),
        'story_create': (app.writing.create, ('title','canon')),
        'story_view': (app.writing.view, ('id',)),
        'story_draft': (app.writing.draft, ('id','revision','content')),
        'story_generate': (lambda *args: app.writing.generate(*args, cancelled=cancelled), ('id','revision','prompt')),
        'story_generate_sentences': (lambda *args: app.writing.generate_sentences(*args, cancelled=cancelled), ('id','revision','prompt','count')),
        'story_preview': (app.writing.preview, ('id','draft_id')),
    }
    action = data.get('action')
    if type(action) is not str or action not in routes:
        raise ValueError()
    function, keys = routes[action]
    if set(data) != {'action', *keys}:
        raise ValueError()
    return function(*(data[key] for key in keys))
