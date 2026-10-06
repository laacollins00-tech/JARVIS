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


class WindowsEndpointTests(unittest.TestCase):
    def setUp(self):
        self.root=Path(__file__).resolve().parents[1]/'.runtime'/('endpoint-test-'+uuid4().hex)
        (self.root/'.venv/Scripts').mkdir(parents=True)
        (self.root/'.venv/Scripts/python.exe').write_bytes(b'test')

    def tearDown(self):shutil.rmtree(self.root)

    def test_health_is_bounded_and_reports_offline(self):
        offline=EndpointController(self.root,urlopen=Mock(side_effect=OSError('offline'))).health()
        self.assertFalse(offline['online']);self.assertEqual(offline['database'],'unavailable')
        value={'ready':True,'version':'1.2','database':'ok','authority':'eligible','model':'local',
               'control':{'stopped':False},'csrf':'must not be copied'}
        online=EndpointController(self.root,urlopen=lambda *a,**k:Response(value)).health()
        self.assertEqual(online,{'online':True,'ready':True,'version':'1.2','database':'ok',
                                 'authority':'eligible','model':'local','stopped':False})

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

    def test_full_app_uses_installed_edge_app_mode_and_fixed_loopback_url(self):
        edge=self.root/'edge/msedge.exe';edge.parent.mkdir();edge.write_bytes(b'test')
        process=Mock(pid=81);popen=Mock(return_value=process)
        controller=EndpointController(self.root,popen=popen)
        controller.start_dashboard=Mock(return_value={'started':False,'health':{'online':True}})
        result=controller.launch_full_app([edge])
        args,kwargs=popen.call_args
        self.assertEqual(args[0],[str(edge.resolve()),'--app='+BASE_URL+'/','--start-maximized'])
        self.assertEqual(Path(kwargs['cwd']),self.root)
        self.assertEqual(result['url'],BASE_URL+'/')
        self.assertFalse(result['dashboard_started'])


if __name__=='__main__':unittest.main()
