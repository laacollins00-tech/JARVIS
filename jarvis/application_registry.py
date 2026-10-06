from dataclasses import dataclass
@dataclass(frozen=True)
class ApprovedApplication:
    id:str;display_name:str;command:tuple[str,...]
class ApplicationRegistry:
    def __init__(self):self._items={}
    def register(self,a):
        if not isinstance(a,ApprovedApplication) or not a.id or a.id in self._items:raise ValueError("invalid or duplicate application")
        self._items[a.id]=a;return a
    def require(self,i):
        if i not in self._items:raise KeyError(i)
        return self._items[i]
    def public(self):return [{"id":a.id,"name":a.display_name} for a in self._items.values()]
def default_applications():
    r=ApplicationRegistry()
    for x in [ApprovedApplication("notepad","Notepad",("notepad.exe",)),ApprovedApplication("calculator","Calculator",("calc.exe",)),ApprovedApplication("explorer","File Explorer",("explorer.exe",))]:r.register(x)
    return r
