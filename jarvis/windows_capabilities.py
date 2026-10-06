import os,subprocess
from .application_registry import default_applications
class WindowsCapabilities:
    """Narrow allowlisted Windows actions; never arbitrary shell text."""
    def __init__(self,applications=None,notification_hook=None):
        self.applications=applications or default_applications();self.notification_hook=notification_hook
    def list_apps(self):return {"applications":self.applications.public()}
    def launch_approved(self,app_id):
        app=self.applications.require(app_id)
        p=subprocess.Popen(list(app.command),shell=False,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        return {"application":app.id,"pid":p.pid,"state":"launched"}
    def reveal(self,path):
        full=os.path.abspath(path)
        if not os.path.exists(full):raise FileNotFoundError(full)
        subprocess.Popen(["explorer.exe","/select,",full],shell=False);return {"path":full,"state":"requested"}
    def notify(self,title,message):
        if not self.notification_hook:return {"state":"unavailable","reason":"notification hook not configured"}
        self.notification_hook(str(title)[:120],str(message)[:500]);return {"state":"requested"}
