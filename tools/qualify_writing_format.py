"""Small live paired comparison; no automatic model retry or prose-quality claim."""
import json
import re
import time
from qualify_source_updates import ROOT,request


def main():
    status,state=request('/api/state');assert status==200
    token=state['chat']['csrf']
    cases=[('Gate','Mira cannot fly. She travels on foot.','Mira reaches a locked gate.',2),
           ('Lantern','Sam carries a red lantern. There is no electricity.','Sam looks for a lost key.',3),
           ('Greenhouse','Nia is inside a greenhouse and stays inside.','Nia discovers a blue flower.',1)]
    results=[]
    path=ROOT/'evidence/BF-writing-format-live.json'
    for title,canon,scene,count in cases:
        status,story=request('/api/workbench',{'action':'story_create','title':'Format qualification: '+title,'canon':canon},token)
        assert status==200
        for mode in ['prompt_only','checked_sentences']:
            data={'action':'story_generate' if mode=='prompt_only' else 'story_generate_sentences',
                  'id':story['id'],'revision':1,'prompt':f'Write exactly {count} short sentences. {scene} No heading or commentary.'}
            if mode=='checked_sentences':data['count']=count
            start=time.monotonic()
            status,result=request('/api/workbench',data,token,timeout=100)
            answer=result.get('answer','')
            # A deliberately simple measurement suited to these abbreviation-free prompts.
            measured=len(re.findall(r'[.!?](?:\s|$)',answer))
            results.append({'case':title,'canon':canon,'mode':mode,'requested_count':count,
                            'http_status':status,'result':result,'elapsed_seconds':round(time.monotonic()-start,3),
                            'measured_terminal_count':measured,'format_pass':status==200 and measured==count})
            path.write_text(json.dumps({'method':'Live pinned local model, paired prompts on three synthetic stories',
                'notice':'Six observations only. Terminal counting is a formatting heuristic, not semantic or prose-quality validation.',
                'results':results},indent=2)+'\n',encoding='utf-8')
            print(title,mode,status,measured,'requested',count,flush=True)
        status,after=request('/api/workbench',{'action':'story_view','id':story['id']},token)
        assert status==200 and after==story
    print('Prompt-only format passes:',sum(r['format_pass'] for r in results if r['mode']=='prompt_only'))
    print('Checked format passes:',sum(r['format_pass'] for r in results if r['mode']=='checked_sentences'))


if __name__=='__main__':main()
