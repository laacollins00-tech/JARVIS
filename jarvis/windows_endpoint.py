"""Native Windows endpoint for the existing loopback JARVIS dashboard."""
from __future__ import annotations

import json
import os
import ctypes
import subprocess
import sys
import threading
import time
import traceback
import urllib.request
import webbrowser
from pathlib import Path


ROOT=Path(__file__).resolve().parent.parent
BASE_URL='http://127.0.0.1:8765'
VIEWS={'dashboard':'','chat':'#chat','voice':'#voice','projects':'#workbench','research':'#research'}
APP_ERROR_LOG=ROOT/'.runtime/endpoint/app-error.log'


def edge_candidates():
    roots=(os.environ.get('ProgramFiles(x86)'),os.environ.get('ProgramFiles'),os.environ.get('LOCALAPPDATA'))
    return [Path(root)/'Microsoft/Edge/Application/msedge.exe' for root in roots if root]


def find_edge(candidates=None):
    for candidate in edge_candidates() if candidates is None else candidates:
        path=Path(candidate).resolve()
        if path.is_file():return path
    raise RuntimeError('Microsoft Edge is required for the full JARVIS app window.')


class EndpointController:
    def __init__(self,root=ROOT,*,urlopen=urllib.request.urlopen,browser=webbrowser.open_new_tab,
                 popen=subprocess.Popen,sleep=time.sleep):
        self.root=Path(root).resolve();self.urlopen=urlopen;self.browser=browser
        self.popen=popen;self.sleep=sleep

    def health(self):
        try:
            with self.urlopen(BASE_URL+'/api/health',timeout=0.8) as response:
                if getattr(response,'status',200)!=200:raise OSError('health_status')
                raw=response.read(65537)
            if len(raw)>65536:raise OSError('health_limit')
            value=json.loads(raw.decode('utf-8'))
            if type(value) is not dict or type(value.get('ready')) is not bool:raise OSError('health_format')
            return {'online':True,'ready':value['ready'],'version':str(value.get('version','unknown'))[:80],
                    'database':str(value.get('database','unknown'))[:80],
                    'authority':str(value.get('authority','unknown'))[:80],
                    'model':str(value.get('model','unknown'))[:120],
                    'stopped':bool(value.get('control',{}).get('stopped',False))}
        except (OSError,ValueError,UnicodeError,json.JSONDecodeError):
            return {'online':False,'ready':False,'version':'unavailable','database':'unavailable',
                    'authority':'unavailable','model':'unavailable','stopped':False}

    def start_dashboard(self):
        current=self.health()
        if current['online']:
            return {'started':False,'health':current}
        python=(self.root/'.venv/Scripts/python.exe').resolve()
        if not python.is_file() or not python.is_relative_to(self.root):
            raise RuntimeError('The JARVIS Python environment is unavailable. Run Setup Jarvis.cmd first.')
        logs=self.root/'.runtime/endpoint';logs.mkdir(parents=True,exist_ok=True)
        log_path=logs/'dashboard.log'
        flags=getattr(subprocess,'CREATE_NO_WINDOW',0)|getattr(subprocess,'DETACHED_PROCESS',0)
        with log_path.open('ab') as log:
            process=self.popen([str(python),'-m','jarvis.dashboard','--port','8765'],cwd=str(self.root),
                               stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,
                               creationflags=flags,close_fds=True)
        for _ in range(50):
            self.sleep(0.2)
            current=self.health()
            if current['online']:
                return {'started':True,'pid':process.pid,'health':current,'log':str(log_path)}
            if process.poll() is not None:break
        raise RuntimeError('JARVIS did not start. Review .runtime\\endpoint\\dashboard.log.')

    def verify_projection_ui(self):
        """Verify the live loopback assets match THIS checkout, not an older server.

        Health alone cannot distinguish two copies of JARVIS on port 8765.
        Compare exact no-store HTML/JS/CSS bytes before launching the desktop app.
        """
        assets = (
            ('/', 'index.html'),
            ('/projection.js', 'projection.js'),
            ('/projection.css', 'projection.css'),
        )
        for route, filename in assets:
            source = self.root / 'jarvis' / 'ui' / filename
            if not source.is_file():
                raise RuntimeError('The new projection interface files are missing. Pull the latest JARVIS source first.')
            expected = source.read_bytes()
            if not expected or len(expected) > 262144:
                raise RuntimeError('The local JARVIS interface asset is invalid: ' + filename)
            try:
                with self.urlopen(BASE_URL + route, timeout=2.0) as response:
                    if getattr(response, 'status', 200) != 200:
                        raise OSError('unexpected_http_status')
                    actual = response.read(len(expected) + 1)
            except (OSError, ValueError) as exc:
                raise RuntimeError('The running dashboard cannot serve the current projection interface. '
                                   'Stop the old dashboard and restart JARVIS from this repository.') from exc
            if actual != expected:
                raise RuntimeError('Port 8765 is serving a different or outdated JARVIS interface. '
                                   'Close the older dashboard, then launch JARVIS from the updated repository.')
        if b'/projection.js' not in (self.root / 'jarvis' / 'ui' / 'index.html').read_bytes():
            raise RuntimeError('The JARVIS app source does not select the projection interface.')
        return True

    def open_view(self,name):
        if type(name) is not str or name not in VIEWS:raise ValueError('unsupported_view')
        url=BASE_URL+'/'+VIEWS[name]
        return {'opened':bool(self.browser(url)),'url':url}

    def launch_full_app(self,edge_paths=None):
        dashboard=self.start_dashboard()
        # Do not silently connect the Windows app to an old dashboard instance.
        self.verify_projection_ui()
        edge=find_edge(edge_paths)
        # A dedicated persistent Edge app profile prevents a previously installed
        # browser app or stale Edge window from hijacking the launch. Both clients
        # still use the identical trusted loopback backend and API.
        profile=(self.root/'.runtime/endpoint/edge-projection-profile').resolve()
        if not profile.is_relative_to(self.root):
            raise RuntimeError('The JARVIS app profile must remain inside the repository runtime.')
        profile.mkdir(parents=True,exist_ok=True)
        app_url=BASE_URL+'/?ui=projection'
        flags=getattr(subprocess,'CREATE_NO_WINDOW',0)|getattr(subprocess,'DETACHED_PROCESS',0)
        process=self.popen([str(edge),'--user-data-dir='+str(profile),
                            '--no-first-run','--app='+app_url,'--start-maximized'],
                           cwd=str(self.root),
                           stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                           creationflags=flags,close_fds=True)
        return {'opened':True,'pid':process.pid,'edge':str(edge),'url':app_url,
                'dashboard_started':dashboard['started']}


class WindowsEndpointApp:
    def __init__(self,controller=None):
        import tkinter as tk
        self.tk=tk;self.controller=controller or EndpointController();self.busy=False
        self.window=tk.Tk();self.window.title('JARVIS Legacy Endpoint Diagnostics')
        self.window.geometry('820x610');self.window.minsize(720,540)
        self.window.configure(bg='#06131d')
        self.status=tk.StringVar(value='CHECKING LOCAL ENDPOINT')
        self.detail=tk.StringVar(value='Observing http://127.0.0.1:8765')
        self.version=tk.StringVar(value='Version: —')
        self.database=tk.StringVar(value='Database: —')
        self.authority=tk.StringVar(value='Authority: —')
        self.model=tk.StringVar(value='Model: —')
        self._build();self.refresh();self.window.after(5000,self._poll)

    def _label(self,parent,text=None,variable=None,**options):
        return self.tk.Label(parent,text=text,textvariable=variable,bg=options.pop('bg','#06131d'),
                             fg=options.pop('fg','#a7eaff'),font=options.pop('font',('Segoe UI',10)),**options)

    def _button(self,parent,text,command,accent=False):
        return self.tk.Button(parent,text=text,command=command,bg='#0a3445' if accent else '#0a2431',
                              fg='#d5f8ff',activebackground='#0d5369',activeforeground='white',
                              disabledforeground='#57717d',relief='flat',bd=0,cursor='hand2',
                              font=('Segoe UI Semibold',10),padx=18,pady=11)

    def _build(self):
        tk=self.tk
        top=tk.Frame(self.window,bg='#071c28',height=118);top.pack(fill='x');top.pack_propagate(False)
        self._label(top,'J A R V I S',fg='#70e6ff',font=('Segoe UI Light',30)).pack(anchor='w',padx=34,pady=(19,0))
        self._label(top,'WINDOWS ENDPOINT  //  LOCAL PC',fg='#6e97a8',font=('Consolas',10)).pack(anchor='w',padx=37,pady=(0,12))
        body=tk.Frame(self.window,bg='#06131d');body.pack(fill='both',expand=True,padx=34,pady=25)
        status=tk.Frame(body,bg='#082431',highlightbackground='#13556d',highlightthickness=1)
        status.pack(fill='x')
        self.status_label=self._label(status,variable=self.status,fg='#ffd77a',bg='#082431',font=('Consolas',13,'bold'))
        self.status_label.pack(anchor='w',padx=20,pady=(17,3))
        self._label(status,variable=self.detail,fg='#8eb4c2',bg='#082431').pack(anchor='w',padx=20,pady=(0,15))
        info=tk.Frame(status,bg='#082431');info.pack(fill='x',padx=20,pady=(0,16))
        for index,var in enumerate((self.version,self.database,self.authority,self.model)):
            self._label(info,variable=var,fg='#b9dbe6',bg='#082431',anchor='w').grid(row=index//2,column=index%2,sticky='w',padx=(0,45),pady=3)
        actions=tk.Frame(body,bg='#06131d');actions.pack(fill='x',pady=22)
        self.start_button=self._button(actions,'Start JARVIS',self.start,accent=True);self.start_button.grid(row=0,column=0,padx=(0,10),pady=6,sticky='ew')
        self._button(actions,'Refresh status',self.refresh).grid(row=0,column=1,padx=10,pady=6,sticky='ew')
        self._button(actions,'Open dashboard',lambda:self.open('dashboard')).grid(row=0,column=2,padx=(10,0),pady=6,sticky='ew')
        for column,(label,name) in enumerate((('Chat','chat'),('Voice','voice'),('Projects','projects'),('Research','research'))):
            self._button(actions,label,lambda view=name:self.open(view)).grid(row=1,column=column,padx=(0 if column==0 else 8,0),pady=8,sticky='ew')
        for column in range(4):actions.columnconfigure(column,weight=1)
        note=tk.Frame(body,bg='#071c28',highlightbackground='#103c4c',highlightthickness=1);note.pack(fill='x',side='bottom')
        self._label(note,'ENDPOINT BOUNDARY',fg='#55d8f5',bg='#071c28',font=('Consolas',10,'bold')).pack(anchor='w',padx=18,pady=(14,4))
        self._label(note,'Uses this Windows account and the existing loopback server. Starting or opening this app does not create new permissions, restore revoked access, activate a microphone, or send data to a cloud service.',
                    fg='#8eb4c2',bg='#071c28',wraplength=710,justify='left').pack(anchor='w',padx=18,pady=(0,15))

    def _set_busy(self,value,message=None):
        self.busy=value;self.start_button.configure(state='disabled' if value else 'normal')
        if message:self.detail.set(message)

    def _apply_health(self,value):
        online=value['online'];ready=value['ready'];stopped=value['stopped']
        if not online:headline,color='OFFLINE','#ff9c8e'
        elif stopped:headline,color='STOPPED BY LOCAL CONTROL','#ff9c8e'
        elif ready:headline,color='ONLINE // READY','#63efb0'
        else:headline,color='ONLINE // ATTENTION NEEDED','#ffd77a'
        self.status.set(headline);self.status_label.configure(fg=color)
        self.detail.set('Loopback endpoint '+('is responding.' if online else 'is not responding. Select Start JARVIS.'))
        self.version.set('Version: '+value['version']);self.database.set('Database: '+value['database'])
        self.authority.set('Authority: '+value['authority']);self.model.set('Model: '+value['model'])
        self.start_button.configure(text='JARVIS is running' if online else 'Start JARVIS',state='disabled' if online or self.busy else 'normal')

    def refresh(self):
        self._apply_health(self.controller.health())

    def _poll(self):
        if not self.busy:self.refresh()
        self.window.after(5000,self._poll)

    def start(self):
        if self.busy:return
        self._set_busy(True,'Starting the trusted local dashboard…')
        def work():
            try:value=self.controller.start_dashboard()['health'];error=None
            except Exception as exc:value=None;error=str(exc)
            self.window.after(0,lambda:self._finished(value,error))
        threading.Thread(target=work,daemon=True).start()

    def _finished(self,value,error):
        self._set_busy(False)
        if error:self.status.set('START FAILED');self.status_label.configure(fg='#ff9c8e');self.detail.set(error);self.refresh()
        else:self._apply_health(value)

    def open(self,name):
        if not self.controller.health()['online']:
            self.detail.set('Start JARVIS before opening a workspace.');return
        self.controller.open_view(name)
        self.detail.set('Opened '+name+' in your default browser.')

    def run(self):self.window.mainloop()


def self_check():
    """Build and render one native window frame without entering the event loop."""
    app=WindowsEndpointApp()
    app.window.update_idletasks()
    result={
        'ok':True,
        'title':app.window.title(),
        'geometry':app.window.geometry(),
        'views':dict(VIEWS),
        'status':app.status.get(),
        'start_control':app.start_button.cget('text'),
        'pid':os.getpid(),
    }
    app.window.destroy()
    return result


def main(argv=None):
    argv=list(sys.argv[1:] if argv is None else argv)
    if argv==['--self-check']:
        print(json.dumps(self_check(),indent=2))
        return 0
    if argv==['--control']:
        WindowsEndpointApp().run()
        return 0
    if argv not in ([],['--app']):
        raise SystemExit('Usage: python -m jarvis.windows_endpoint [--app|--control|--self-check]')
    try:
        EndpointController().launch_full_app()
    except Exception:
        APP_ERROR_LOG.parent.mkdir(parents=True,exist_ok=True)
        APP_ERROR_LOG.write_text(traceback.format_exc(),encoding='utf-8')
        if os.name == 'nt':
            try:
                ctypes.windll.user32.MessageBoxW(
                    None, str(sys.exc_info()[1])[:900] +
                    '\\n\\nDetails: .runtime\\\\endpoint\\\\app-error.log',
                    'JARVIS Windows app could not launch', 0x10)
            except Exception:
                pass
        raise
    return 0


if __name__=='__main__':main()
