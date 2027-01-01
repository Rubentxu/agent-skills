"""Read-only differential checks using a checkout's own fixture builders."""
from pathlib import Path
import sys
skills = Path(sys.argv[1]).resolve() / 'skills'
sys.path[:0] = [str(skills / name / 'tests') for name in ('delegated-task-loop','delivery-first-testing')]
from test_relay import sample, digest, schedule, journal, compile_baton, validate_successor
from test_verification_plan import fixture, candidate, compile_plan

e,o=sample()
e["deliveryTarget"]["consumerJourney"][0]["surface"]="native"
o["checkpoint"]["briefDigest"]=digest(e)
b=compile_baton(e,o)
n=dict(e, attemptId="next", pacing=schedule("default",1000,4600),
       continuity=dict(previousAttemptId=e["attemptId"], batonRef="baton", batonDigest=digest(b)))
target=e['deliveryTarget']
for name,patch in [('unchanged',{}),('other authority',{'authorityRef':'other'}),
                   ('substitute web',{'consumerJourney':[dict(target['consumerJourney'][0],surface='web')]})]:
    try:
        v=validate_successor(e,b,dict(n, deliveryTarget=target|patch),o,journal(e,b,n))
        print(name,v['status'],v['freshEyes'].get('pendingJourney'))
    except ValueError as ex:
        print(name,'rejected',str(ex))
for mandatory in [False,True]:
    p=compile_plan(fixture() | {'budgetMs':30, 'candidates':[
       candidate('small',['AC1'],cost=1, mandatory=mandatory),
       candidate('broad',['AC1','AC2'],cost=30)]})
    print('mandatory',mandatory,[c['id'] for c in p['checks']],p['overBudget'])
