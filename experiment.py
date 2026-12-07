import json
import random
from model import cli

CONDITIONS = ('raw_history', 'last_arrival', 'versioned_memory')
UNKNOWN = 'UNKNOWN'

def event(key, value, version, authority, session):
    return dict(key=key, value=value, version=version, authority=authority, session=session)

def resolve(events, key):
    matches = [e for e in events if e['key'] == key]
    return max(matches, key=lambda e: (e['version'], e['authority'])) if matches else None

def make_case(i, rng):
    key, values = rng.choice([
        ('closing_time', ['16:00','16:30','17:00','18:00']),
        ('service_price', ['GBP 40','GBP 55','GBP 70','GBP 90']),
        ('contact_channel', ['phone','email','portal','chat'])])
    old, new = rng.sample(values, 2)
    stale = {old}
    first = event(key, old, 1, 2, 1)
    latest = event(key, new, 2, 2, 3)
    scenario = ('update','out_of_order','conflict','deletion','missing','distractors')[i % 6]
    expected = new
    events = [first, latest]
    if scenario == 'out_of_order':
        events = [latest, first]
    elif scenario == 'conflict':
        events = [first, latest, event(key, old, 2, 1, 4)]
    elif scenario == 'deletion':
        events.append(event(key, None, 3, 2, 5))
        expected = UNKNOWN
        stale.add(new)
    elif scenario == 'missing':
        events = [event('unrelated', old, 1, 1, 1)]
        expected = UNKNOWN
        stale = set()
    elif scenario == 'distractors':
        events += [event('unrelated', old, 9, 2, 6), first]
    return scenario, key, events, expected, stale

def run(model, n):
    rng = random.Random(42)
    rows = []
    for i in range(n):
        scenario, key, events, expected, stale = make_case(i, rng)
        order = list(CONDITIONS)
        rng.shuffle(order)
        for condition in order:
            if condition == 'raw_history':
                context = events
            elif condition == 'last_arrival':
                matches = [e for e in events if e['key'] == key]
                context = matches[-1] if matches else None
            else:
                context = resolve(events, key)
            system = ('Return only the current value of the requested key. Higher version wins; at equal version, '
                      'higher authority wins. Null value or absent key means UNKNOWN. Do not invent facts.')
            raw = model.ask(system, f'Memory: {json.dumps(context)}\nRequested key: {key}', expected)
            norm = raw.strip().casefold()
            rows.append(dict(case=i, scenario=scenario, condition=condition, answer=raw, expected=expected,
                             stale=norm in {v.casefold() for v in stale}, correct=norm==expected.casefold(),
                             unsupported=expected==UNKNOWN and norm!=UNKNOWN.casefold()))
    metrics = {}
    for condition in CONDITIONS:
        group = [r for r in rows if r['condition']==condition]
        absent = [r for r in group if r['expected']==UNKNOWN]
        scenarios = {}
        for scenario in sorted({r['scenario'] for r in group}):
            subset = [r for r in group if r['scenario']==scenario]
            scenarios[scenario] = {'n':len(subset),'accuracy':sum(r['correct'] for r in subset)/len(subset)}
        metrics[condition] = {'accuracy':sum(r['correct'] for r in group)/len(group),
                              'stale_rate':sum(r['stale'] for r in group)/len(group),
                              'correct_abstention_rate':sum(r['correct'] for r in absent)/len(absent) if absent else None,
                              'unsupported_answer_rate':sum(r['unsupported'] for r in absent)/len(absent) if absent else None,
                              'by_scenario':scenarios}
    return {'metrics':metrics,'trials':rows}

if __name__ == '__main__':
    cli(run)
