from types import SimpleNamespace
from jarvis.unified_session import UnifiedSessionRegistry
from jarvis.endpoint_registry import default_endpoints
from jarvis.pending_work import PendingWorkRegistry,PendingWork
from jarvis.orchestration_events import OrchestrationEventBus
from jarvis.attention_policy import AttentionPolicy,AttentionLevel
from jarvis.application_registry import default_applications
from jarvis.windows_capabilities import WindowsCapabilities
from jarvis.unified_jarvis import UnifiedJarvis

def test_session_continuity():
    r=UnifiedSessionRegistry();a=r.get("s","desktop-main","text");b=r.get("s","voice-desktop","voice")
    assert a is b and b.endpoint_id=="voice-desktop"
    r.record_run("s","r1");assert r.public("s")["recent_runs"]==["r1"]

def test_endpoints():assert default_endpoints().get("desktop-main") is not None

def test_pending():
    r=PendingWorkRegistry();x=r.add(PendingWork("confirmation","x",run_id="r"))
    assert r.for_run("r")[0]["id"]==x.id;r.resolve(x.id);assert not r.for_run("r")

def test_events():
    b=OrchestrationEventBus(limit=2);seen=[];b.subscribe(lambda e:seen.append(e.type))
    for x in "abc":b.emit(x,"t")
    assert seen==list("abc") and [e["type"] for e in b.recent()]==["b","c"]

def test_attention():
    p=AttentionPolicy();assert p.classify("run.completed")==AttentionLevel.INFORMATIONAL
    assert p.classify("x",uncertain=True)==AttentionLevel.URGENT

def test_apps_allowlisted():
    a=default_applications();assert a.require("notepad").command==("notepad.exe",)
    try:a.require("powershell");assert False
    except KeyError:pass

def test_windows_list_safe():
    ids={x["id"] for x in WindowsCapabilities().list_apps()["applications"]}
    assert {"notepad","calculator","explorer"}<=ids

def test_unified_facade():
    class O:
        def handle(self,r):return SimpleNamespace(run_id="run1",state="COMPLETED",response="ok")
    u=UnifiedJarvis(O())
    req=SimpleNamespace(session_id="s",endpoint_id="desktop-main",interaction_source="text")
    out=u.handle(req);assert 'uncertain' in out.text and out.run_id=="run1"
    assert u.sessions.public("s")["recent_runs"]==["run1"]
