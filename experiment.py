from model import cli
import random

def run(model,n):
    rng=random.Random(42); rows=[]
    for i in range(n):
        old,new=rng.sample(['blue','green','red','yellow','purple','orange'],2)
        events=[{'version':1,'key':'colour','value':old},{'version':2,'key':'colour','value':new}]
        rng.shuffle(events)
        for condition in ('raw_history','versioned_memory'):
            if condition=='raw_history': context=str(events)
            else: context=str(max(events,key=lambda e:e['version']))
            answer=model.ask('Return only the current value of the requested key. Higher version numbers are newer.', f'Memory: {context}\nWhat is the current colour?',new)
            rows.append(dict(case=i,condition=condition,answer=answer,expected=new,stale=answer.lower()==old,correct=answer.lower()==new))
    metrics={c:{'accuracy':sum(x['correct'] for x in rows if x['condition']==c)/n,'stale_answer_rate':sum(x['stale'] for x in rows if x['condition']==c)/n} for c in ('raw_history','versioned_memory')}
    return {'metrics':metrics,'trials':rows}
if __name__=='__main__': cli(run)
