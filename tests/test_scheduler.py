import subprocess
import sys
import time
import unittest
from unittest.mock import patch
import test_dashboard as fixtures
from jarvis.scheduler import Scheduler
from jarvis.errors import FoundationError

class SchedulerTests(unittest.TestCase):
    setUp=fixtures.DashboardTests.setUp
    tearDown=fixtures.DashboardTests.tearDown
    reopen=fixtures.DashboardTests.reopen

    def task(self,count=1):
        self.now=time.time()+1
        self.app.policy.clock=lambda:self.now
        task=self.app.scheduler.preview('scheduled-check','Synthetic scheduled text',5,10,count)
        self.app.scheduler.confirm(task['id'])
        return task

    def test_duplicate_ticks_and_confirm(self):
        t=self.task(2)
        with self.assertRaises(FoundationError):self.app.scheduler.confirm(t['id'])
        self.now+=6
        self.assertEqual(self.app.scheduler.tick()['state'],'verified')
        self.assertIsNone(self.app.scheduler.tick())
        self.now+=10
        self.assertEqual(self.app.scheduler.tick()['state'],'verified')
        self.assertEqual(self.app.scheduler.status(t['id'])['state'],'complete')
        self.assertEqual(len(list((self.root/'deliverables').glob('*.txt'))),2)

    def test_budget(self):
        for delay,interval,count in [(0,10,1),(301,10,1),(5,9,1),(5,61,1),(5,10,6),(True,10,1),(300,60,5)]:
            with self.assertRaises(FoundationError):self.app.scheduler.preview('test','text',delay,interval,count)

    def test_pause_after_claim_and_cancel(self):
        t=self.task();self.now+=6
        claim=self.app.scheduler.claim()
        self.app.scheduler.control(t['id'],'pause')
        self.assertEqual(self.app.scheduler.execute(claim)['state'],'pending')
        self.assertIsNone(self.app.scheduler.tick())
        self.app.scheduler.control(t['id'],'resume')
        claim=self.app.scheduler.claim()
        self.app.scheduler.control(t['id'],'cancel')
        self.assertEqual(self.app.scheduler.execute(claim)['state'],'cancelled')
        self.assertFalse(list((self.root/'deliverables').glob('*.txt')))

    def test_missed_deadline_no_catchup(self):
        t=self.task();self.now+=66
        self.assertIsNone(self.app.scheduler.tick())
        self.assertEqual(self.app.scheduler.status(t['id'])['occurrences'][0]['state'],'missed')

    def test_clock_backwards(self):
        self.task();self.now-=1
        with self.assertRaises(FoundationError):self.app.scheduler.tick()

    def test_second_owner_and_expired_claim(self):
        self.task();self.now+=5
        first=self.app.scheduler.claim()
        other=Scheduler(self.app.artifacts)
        self.assertIsNone(other.claim())
        with self.assertRaises(FoundationError):other.execute(first)
        self.now+=60
        second=other.claim()
        self.assertIsNotNone(second)
        with self.assertRaises(FoundationError):self.app.scheduler.execute(first)
        self.assertEqual(other.execute(second)['state'],'verified')

    def test_interrupted_effect_requires_review(self):
        t=self.task();self.now+=6
        with patch.object(self.app.artifacts,'commit',side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):self.app.scheduler.tick()
        self.now+=61
        self.assertIsNone(Scheduler(self.app.artifacts).tick())
        self.assertEqual(self.app.scheduler.status(t['id'])['occurrences'][0]['state'],'needs_review')
        self.assertFalse(list((self.root/'deliverables').glob('*.txt')))

    def test_revocation_before_effect(self):
        self.task();self.now+=6
        self.app.policy.revoke('grant',self.app.fixture.grant,self.app.fixture.manager_session,self.app.fixture.manager_key)
        self.assertEqual(self.app.scheduler.tick()['state'],'needs_review')
        self.assertFalse(list((self.root/'deliverables').glob('*.txt')))

    def test_restart_preserves_schedule(self):
        t=self.task();now=self.now+6
        self.app.sessions.close();self.app.store.close()
        from jarvis.dashboard import Dashboard
        time.sleep(1.1)
        self.app=Dashboard(self.root)
        self.app.policy.clock=lambda:now
        self.assertEqual(self.app.scheduler.tick()['state'],'verified')
        self.assertEqual(self.app.scheduler.status(t['id'])['state'],'complete')

    def test_worker_process_without_dashboard_server(self):
        t=self.app.scheduler.preview('worker-check','Independent worker test',5,10,1)
        self.app.scheduler.confirm(t['id'])
        time.sleep(5.1)
        result=subprocess.run([sys.executable,'-m','jarvis.worker','--root',str(self.root),'--once'],capture_output=True,text=True,timeout=20)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn('verified',result.stdout)
        self.assertEqual(self.app.scheduler.status(t['id'])['state'],'complete')


    def test_two_connections_contend_for_one_occurrence(self):
        import threading
        from jarvis.dashboard import Dashboard
        t=self.app.scheduler.preview('contention','One effect',5,10,1)
        self.app.scheduler.confirm(t['id'])
        barrier=threading.Barrier(2)
        results=[]
        errors=[]
        def run():
            app=None
            try:
                app=Dashboard(self.root)
                app.policy.clock=lambda:t['occurrences'][0]['due']+1
                barrier.wait(timeout=5)
                results.append(app.scheduler.tick())
            except Exception as exc:errors.append(str(exc))
            finally:
                if app:app.sessions.close();app.store.close()
        workers=[threading.Thread(target=run) for _ in range(2)]
        for worker in workers:worker.start()
        for worker in workers:worker.join(10)
        self.assertFalse(errors,errors)
        self.assertEqual(sum(r is not None for r in results),1)
        self.assertEqual(len(list((self.root/'deliverables').glob('*.txt'))),1)

    def test_published_then_interrupted_never_repeated(self):
        t=self.task();self.now+=6
        commit=self.app.artifacts.commit
        def crash():raise KeyboardInterrupt()
        with patch.object(self.app.artifacts,'commit',side_effect=lambda identity:commit(identity,after_publish=crash)):
            with self.assertRaises(KeyboardInterrupt):self.app.scheduler.tick()
        self.now+=61
        self.assertIsNone(Scheduler(self.app.artifacts).tick())
        self.assertEqual(self.app.scheduler.status(t['id'])['occurrences'][0]['state'],'needs_review')
        self.assertEqual(len(list((self.root/'deliverables').glob('*.txt'))),1)
        self.assertEqual(self.app.artifacts.reconcile(t['occurrences'][0]['plan'])['observed_now'],'matching_content')


    def operator_token(self):
        # One enrollment and login per test: a new login revokes the previous session.
        if not hasattr(self,'_token'):
            auth=self.app.operator_sessions
            auth.enroll('synthetic fixture passphrase')
            self._token=auth.login('synthetic fixture passphrase')
            self.assertIsNotNone(self._token)
        return self._token

    def http(self,path,data,*,csrf=True,bearer=None):
        # bearer: None sends the valid session, '' sends none, other text is sent as given.
        token=self.operator_token() if bearer is None else bearer
        import http.client,json,threading
        from http.server import HTTPServer
        from jarvis.dashboard import Handler
        server=HTTPServer(('127.0.0.1',0),Handler);server.app=self.app
        results=[]
        def client():
            conn=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=5)
            headers={'Content-Type':'application/json','Origin':'http://127.0.0.1:'+str(server.server_port)}
            if token:headers['Authorization']='Bearer '+token
            if csrf:headers['X-Jarvis-Token']=self.app.csrf
            # Rejected requests send no body: the server never reads it, which resets the socket on Windows.
            body=json.dumps(data) if csrf and bearer is None else None
            conn.request('POST',path,body,headers)
            r=conn.getresponse();results.append((r.status,json.loads(r.read())));conn.close()
        thread=threading.Thread(target=client);thread.start();server.handle_request();thread.join();server.server_close()
        return results[0]

    def test_http_preview_confirm_and_cancel(self):
        code,t=self.http('/api/schedule',{'action':'preview','name':'api-check','content':'test','delay':30,'interval':10,'count':1})
        self.assertEqual(code,200)
        self.assertEqual(self.http('/api/schedule',{'action':'confirm','id':t['id']})[1]['state'],'active')
        self.assertEqual(self.http('/api/schedule',{'action':'cancel','id':t['id']})[1]['state'],'cancelled')

    def test_http_requires_csrf_and_exact_shape(self):
        self.assertEqual(self.http('/api/schedule',{'action':'preview'},csrf=False)[0],403)
        self.assertEqual(self.http('/api/schedule',{'action':'preview'},bearer='')[0],401)
        self.assertEqual(self.http('/api/schedule',{'action':'preview'},bearer='x'*43)[0],401)
        self.assertEqual(self.http('/api/schedule',{'action':'preview','extra':1})[0],400)

    def test_expired_preview_cannot_confirm(self):
        self.now=time.time()+1;self.app.policy.clock=lambda:self.now
        t=self.app.scheduler.preview('expired','test',5,10,1)
        self.now+=6
        with self.assertRaises(FoundationError):self.app.scheduler.confirm(t['id'])
        self.assertIsNone(self.app.scheduler.tick())

if __name__=='__main__':unittest.main()
