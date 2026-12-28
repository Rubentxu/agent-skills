#!/usr/bin/env python3
"""Pure routing over caller observations and bundled catalogs; no execution."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
INTENTS = ('feature', 'bug', 'refactor', 'contract', 'design', 'review', 'delivery')
STATES = {
    'mode': ('worker', 'autonomous'),
    'authority': ('confirmed', 'unknown', 'conflict'),
    'budget': ('available', 'exhausted', 'unknown'),
    'operation': ('clear', 'adoptable', 'unresolved'),
    'context': ('sufficient', 'missing', 'stale', 'unknown'),
    'change': ('not-started', 'in-progress', 'candidate', 'unknown'),
    'verification': ('pending', 'sufficient', 'insufficient', 'unknown'),
}


def catalog(name, key):
    data = json.loads((ROOT / 'references' / name).read_text(encoding='utf-8'))
    if data['schema_version'] != 1:
        raise ValueError('Unsupported catalog version')
    rows = data[key]
    if len({r['id'] for r in rows}) != len(rows):
        raise ValueError('Duplicate catalog identifiers')
    return {r['id']: r for r in rows}


def lens_link(lens):
    href = lens['href']
    path = (ROOT / href).resolve()
    if not path.is_relative_to(ROOT.resolve()) or not path.is_file():
        raise ValueError('Invalid lens path')
    return {'rel': 'read-lens', 'id': lens['id'], 'href': href, 'why': lens['purpose']}


def route(state):
    if not isinstance(state, dict) or type(state.get('schema_version')) is not int or state['schema_version'] != 1:
        raise ValueError('Expected session schema_version 1')
    intent = state.get('intent')
    if intent not in (*INTENTS, 'catalog'):
        raise ValueError('Unknown intent')
    lenses = catalog('lens-registry.json', 'lenses')
    skills = catalog('skill-registry.json', 'related_skills')
    if intent == 'catalog':
        return {'schema_version': 1, 'decision': 'catalog', 'advisory': True,
                '_links': [lens_link(lens) for lens in lenses.values()],
                'known_skills': sorted(skills)}
    for key, allowed in STATES.items():
        if state.get(key) not in allowed:
            raise ValueError(f'Invalid or absent {key}')
    if set(state) - {'schema_version', 'intent', 'need', 'placement', 'available_skills', 'signals', *STATES}:
        raise ValueError('Unknown session field')
    placement = state.get('placement', 'pending')
    if placement not in ('pending', 'reuse', 'extend', 'prepare', 'separate', 'out-of-scope'):
        raise ValueError('Invalid placement decision')
    need = state.get('need')
    if need is not None and (not isinstance(need, str) or need not in lenses):
        raise ValueError('Unknown need')
    available = state.get('available_skills', [])
    if not isinstance(available, list) or any(not isinstance(x, str) or not x.strip() for x in available):
        raise ValueError('Invalid available_skills')
    if len(set(available)) != len(available):
        raise ValueError('Duplicate available_skills')

    signals = state.get('signals', [])
    known_signals = {signal for item in (*skills.values(), *lenses.values())
                     for signal in item.get('signals', [])}
    if not isinstance(signals, list) or any(not isinstance(x, str) or x not in known_signals for x in signals):
        raise ValueError('Invalid signals')
    if len(set(signals)) != len(signals):
        raise ValueError('Duplicate signals')

    def result(decision, why, lens=None, allow_skills=False):
        links = [] if lens is None else [lens_link(lenses[lens])]
        if lens and allow_skills:
            links.extend({'rel': 'consider-skill', 'id': key, 'why': skills[key]['purpose']}
                         for key in lenses[lens]['providers'] if key in available and key in skills
                         and set(skills[key].get('signals', [])).issubset(signals))
        return {'schema_version': 1, 'decision': decision, 'why': why,
                'mode': state['mode'], 'advisory': True, '_links': links}

    if state['authority'] != 'confirmed':
        return result('resolve-authority', 'Clarify scope, policy and effective authority before effects')
    if state['budget'] == 'exhausted':
        return result('checkpoint', 'Preserve candidate, operations and pending guarantees; return control')
    if state['operation'] != 'clear':
        return result('reconcile-operation', 'Adopt or reconcile the existing operation; do not relaunch')
    if state['budget'] == 'unknown':
        return result('clarify-budget', 'Resolve the applicable budget before expensive or new work')
    if state['context'] != 'sufficient':
        return result('resolve-context', 'Resolve only material missing or stale context', 'comprehension', True)
    if state['change'] == 'unknown':
        return result('inspect-candidate', 'Recover current change state; avoid rewriting existing work')
    if state['change'] == 'candidate':
        if state['verification'] == 'sufficient':
            decision = 'return-result' if state['mode'] == 'worker' else 'deliver-result'
            return result(decision, 'Caller reports sufficient assigned evidence; acceptance remains with its authority')
        return result('verify-candidate', 'Resolve assigned guarantees and preserve independent requirements', 'verification-delivery', True)
    if (intent in ('feature', 'bug', 'refactor', 'contract')
            and placement == 'pending' and need in (None, 'preventive-review')):
        review = result('resolve-need', 'Decide ownership, preserved behavior and test before editing', 'preventive-review')
        observed = set(signals)
        for lens in lenses.values():
            matched = sorted(observed.intersection(lens.get('signals', [])))
            if matched:
                review['_links'].append({**lens_link(lens), 'matched_signals': matched})
        return review
    if need is not None:
        return result('resolve-need', 'One material question before continuing; reobserve afterwards', need, True)
    if intent == 'review':
        return result('review-scope', 'Review only authorized scope; do not edit by default', 'quality-intelligence', True)
    if intent == 'delivery':
        return result('inspect-candidate', 'Delivery requires a recoverable candidate', 'verification-delivery', True)
    if intent == 'design':
        return result('propose-design', 'Resolve design question; implementation requires its own authorized scope', 'evolutionary-design', True)
    if placement == 'out-of-scope':
        return result('checkpoint', 'Required change exceeds scope; preserve findings and return control')
    return result('implement', f'Placement selected: {placement}. Preserve the contract and check the diff')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('session', help='JSON observation file or - for stdin')
    args = parser.parse_args()
    try:
        data = json.load(sys.stdin) if args.session == '-' else json.loads(Path(args.session).read_text(encoding='utf-8'))
        print(json.dumps(route(data), indent=2, ensure_ascii=False))
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
