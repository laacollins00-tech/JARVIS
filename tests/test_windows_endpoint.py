import json
import shutil
import unittest
from pathlib import Path
from uuid import uuid4
from unittest.mock import Mock

from jarvis.windows_endpoint import BASE_URL,EndpointController,main


class Response:
    status=200
    def __init__(self,value):self.value=json.dumps(value).encode()
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def read(self,limit):return self.value


class BytesResponse:
    status=200
    def __init__(self,content):self.content=content
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def read(self,limit):return self.content[:limit]


class WindowsEndpointTests(unittest.TestCase):
    def setUp(self):
        self.root=Path(__file__).resolve().parents[1]/'.runtime'/('endpoint-test-'+uuid4().hex)
        (self.root/'.venv/Scripts').mkdir(parents=True)
        (self.root/'.venv/Scripts/python.exe').write_bytes(b'test')

    def tearDown(self):shutil.rmtree(self.root)

    def test_health_is_bounded_and_reports_offline(self):
        offline=EndpointController(self.root,urlopen=Mock(side_effect=OSError('offline'))).health()
        self.assertFalse(offline['online']);self.assertEqual(offline['database'],'unavailable')
        value={'service':'jarvis','authentication':'required'}
        fetch=Mock(side_effect=lambda *a,**k:Response(value))
        online=EndpointController(self.root,urlopen=fetch).health()
        self.assertEqual(online,{'online':True,'ready':False,'version':'sign in required',
                                 'database':'sign in required','authority':'sign in required',
                                 'model':'sign in required','stopped':False})
        fetch.assert_called_once_with(BASE_URL+'/api/ping',timeout=0.8)

    def test_opening_is_limited_to_fixed_loopback_views(self):
        browser=Mock(return_value=True);controller=EndpointController(self.root,browser=browser)
        self.assertEqual(controller.open_view('voice')['url'],BASE_URL+'/#voice')
        browser.assert_called_once_with(BASE_URL+'/#voice')
        self.assertEqual(controller.open_view('projects')['url'],BASE_URL+'/#workbench')
        with self.assertRaises(ValueError):controller.open_view('https://example.com')

    def test_existing_dashboard_is_not_started_twice(self):
        popen=Mock();controller=EndpointController(self.root,popen=popen)
        controller.health=Mock(return_value={'online':True,'ready':True})
        self.assertFalse(controller.start_dashboard()['started']);popen.assert_not_called()

    def test_start_uses_fixed_module_port_and_project_directory(self):
        process=Mock(pid=42);process.poll.return_value=None;popen=Mock(return_value=process)
        controller=EndpointController(self.root,popen=popen,sleep=lambda _:None)
        controller.health=Mock(side_effect=[{'online':False},{'online':True,'ready':True}])
        result=controller.start_dashboard()
        self.assertTrue(result['started']);self.assertEqual(result['pid'],42)
        args,kwargs=popen.call_args
        self.assertEqual(args[0][1:],['-m','jarvis.dashboard','--port','8765'])
        self.assertEqual(Path(kwargs['cwd']),self.root)
        self.assertEqual(Path(result['log']),self.root/'.runtime/endpoint/dashboard.log')

    def test_unknown_command_line_argument_is_rejected(self):
        with self.assertRaises(SystemExit):main(['--open-any-url'])

    def test_full_app_uses_isolated_edge_profile_and_projection_url(self):
        edge=self.root/'edge/msedge.exe';edge.parent.mkdir();edge.write_bytes(b'test')
        process=Mock(pid=81);popen=Mock(return_value=process)
        controller=EndpointController(self.root,popen=popen)
        controller.start_dashboard=Mock(return_value={'started':False,'health':{'online':True}})
        controller.verify_projection_ui=Mock(return_value=True)
        result=controller.launch_full_app([edge])
        controller.verify_projection_ui.assert_called_once_with()
        args,kwargs=popen.call_args
        profile=(self.root/'.runtime/endpoint/edge-projection-profile').resolve()
        self.assertEqual(args[0],[str(edge.resolve()),'--user-data-dir='+str(profile),
                                  '--no-first-run','--app='+BASE_URL+'/?ui=projection','--start-maximized'])
        self.assertTrue(profile.is_dir())
        self.assertEqual(Path(kwargs['cwd']),self.root)
        self.assertEqual(result['url'],BASE_URL+'/?ui=projection')
        self.assertFalse(result['dashboard_started'])

    def test_running_projection_assets_match_current_checkout(self):
        ui=self.root/'jarvis/ui';ui.mkdir(parents=True)
        blobs={
            '/':b'<html><script src="/projection.js"></script></html>',
            '/projection.js':b"(() => {const root='pj-shell'})();",
            '/projection.css':b'#pj-shell{color:#ccc}',
        }
        for route,file in (('/','index.html'),('/projection.js','projection.js'),
                           ('/projection.css','projection.css')):
            (ui/file).write_bytes(blobs[route])
        calls=[]
        def respond(url,timeout):
            calls.append(url)
            return BytesResponse(blobs[url.removeprefix(BASE_URL)])
        controller=EndpointController(self.root,urlopen=respond)
        self.assertTrue(controller.verify_projection_ui())
        self.assertEqual(calls,[BASE_URL+'/',BASE_URL+'/projection.js',BASE_URL+'/projection.css'])

        # A listening old JARVIS process must not silently receive the app launch.
        blobs['/projection.js']=b'outdated application script'
        with self.assertRaisesRegex(RuntimeError,'outdated JARVIS'):
            controller.verify_projection_ui()

    def test_missing_projection_assets_fail_closed(self):
        controller=EndpointController(self.root,urlopen=Mock())
        with self.assertRaisesRegex(RuntimeError,'files are missing'):
            controller.verify_projection_ui()
        controller.urlopen.assert_not_called()

    def test_mismatched_dashboard_blocks_edge_launch(self):
        controller=EndpointController(self.root,popen=Mock())
        controller.start_dashboard=Mock(return_value={'started':False,'health':{'online':True}})
        controller.verify_projection_ui=Mock(side_effect=RuntimeError('old source'))
        with self.assertRaisesRegex(RuntimeError,'old source'):
            controller.launch_full_app()
        controller.popen.assert_not_called()


if __name__=='__main__':unittest.main()
