from dataclasses import dataclass,field,asdict
@dataclass
class JarvisResponse:
    text:str;speech:str|None=None;primary_object:dict|None=None;supporting_objects:list=field(default_factory=list)
    receipts:list=field(default_factory=list);suggested_focus:str|None=None;target_endpoint:str="desktop-main"
    run_id:str|None=None;state:str="COMPLETED"
    def public(self):return asdict(self)
