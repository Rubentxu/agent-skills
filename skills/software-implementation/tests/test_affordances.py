import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from affordances import route


def session(**changes):
    return dict({'schema_version': 1, 'intent': 'feature', 'mode': 'worker',
                 'authority': 'confirmed', 'budget': 'available', 'operation': 'clear',
                 'context': 'sufficient', 'change': 'not-started',
                 'verification': 'pending'}, **changes)


class RouterTests(unittest.TestCase):
    def test_prevention_before_clear_or_resumed_edit(self):
        for intent in ('feature', 'bug', 'refactor', 'contract'):
            for mode in ('worker', 'autonomous'):
                for change in ('not-started', 'in-progress'):
                    out = route(session(intent=intent, mode=mode, change=change))
                    self.assertEqual(out['decision'], 'resolve-need')
                    self.assertEqual([x['id'] for x in out['_links']], ['preventive-review'])

    def test_decision_is_local_not_authority(self):
        for choice in ('reuse', 'extend', 'prepare', 'separate'):
            self.assertEqual(route(session(placement=choice))['decision'], 'implement')
            for intent in ('review', 'design', 'delivery'):
                self.assertNotEqual(route(session(intent=intent, placement=choice))['decision'], 'implement')
            self.assertEqual(route(session(placement=choice, authority='conflict'))['decision'], 'resolve-authority')
        self.assertEqual(route(session(placement='out-of-scope'))['decision'], 'checkpoint')
        for bad in (True, 'done', None, []):
            with self.assertRaises(ValueError):
                route(session(placement=bad))

    def test_deepening_is_selective(self):
        for need in ('responsibility-analysis', 'semantic-types', 'coupling-analysis',
                     'code-lifecycle', 'test-economics'):
            out = route(session(need=need))
            self.assertEqual([x['id'] for x in out['_links']], [need])
            self.assertEqual(out['decision'], 'resolve-need')

    def test_fast_path_does_not_activate_skills(self):
        out = route(session(placement='extend', available_skills=['cognicode', 'guard-engineering']))
        self.assertEqual(out['decision'], 'implement')
        self.assertEqual(out['_links'], [])
        self.assertTrue(out['advisory'])

    def test_missing_authority_precedes_advice(self):
        self.assertEqual(route(session(authority='unknown', need='quality-intelligence'))['decision'], 'resolve-authority')

    def test_budget_and_operation(self):
        self.assertEqual(route(session(budget='exhausted', operation='adoptable'))['decision'], 'checkpoint')
        self.assertEqual(route(session(operation='unresolved'))['decision'], 'reconcile-operation')
        self.assertEqual(route(session(budget='unknown'))['decision'], 'clarify-budget')

    def test_context_discovery_only_installed(self):
        out = route(session(context='stale', available_skills=['cognicode', 'not-a-skill']))
        self.assertEqual(out['decision'], 'resolve-context')
        self.assertEqual([x['id'] for x in out['_links']], ['comprehension', 'cognicode'])
        self.assertEqual(len(route(session(context='missing'))['_links']), 1)

    def test_guard_optional_and_not_gate(self):
        out = route(session(need='quality-intelligence', available_skills=['guard-engineering']))
        self.assertEqual(out['decision'], 'resolve-need')
        self.assertEqual(out['_links'][-1]['id'], 'guard-engineering')
        done = route(session(change='candidate', verification='sufficient', need='quality-intelligence'))
        self.assertEqual(done['decision'], 'return-result')
        self.assertEqual(done['_links'], [])

    def test_specialists_require_relevance(self):
        available = ['delivery-first-testing', 'pipelinek-local-ci', 'distribution-first-release', 'agent-secretless']
        state = session(change='candidate', available_skills=available)
        self.assertEqual([x['id'] for x in route(state)['_links']],
                         ['verification-delivery', 'delivery-first-testing'])
        state['signals'] = ['pipelinek-runner']
        self.assertEqual([x['id'] for x in route(state)['_links']],
                         ['verification-delivery', 'delivery-first-testing', 'pipelinek-local-ci'])

    def test_ux_requires_an_explicit_need_and_an_available_provider(self):
        for state in (session(need='quality-intelligence'), session(change='candidate')):
            self.assertEqual(len(route(dict(state, signals=['usability-research']))['_links']), 1)
            state['available_skills'] = ['ux-research']
            self.assertEqual(len(route(state)['_links']), 1)
            state['signals'] = ['usability-research']
            self.assertEqual(route(state)['_links'][-1]['id'], 'ux-research')
        self.assertEqual(route(dict(state, verification='sufficient'))['_links'], [])

    def test_candidate_and_acceptance(self):
        for status in ('pending', 'unknown', 'insufficient'):
            self.assertEqual(route(session(change='candidate', verification=status))['decision'], 'verify-candidate')
        self.assertEqual(route(session(change='candidate', verification='sufficient', mode='autonomous'))['decision'], 'deliver-result')
        self.assertEqual(route(session(intent='delivery'))['decision'], 'inspect-candidate')

    def test_read_only_intents(self):
        self.assertEqual(route(session(intent='review'))['decision'], 'review-scope')
        self.assertEqual(route(session(intent='design'))['decision'], 'propose-design')

    def test_catalog_and_bad_input(self):
        out = route({'schema_version': 1, 'intent': 'catalog'})
        self.assertEqual(len(out['_links']), 15)
        self.assertIn('delivery-first-testing', out['known_skills'])
        for bad in (session(schema_version=True), session(need='../evil'), session(available_skills='cognicode'),
                    session(authority='PASS'), session(extra='execute'), session(available_skills=['x', 'x']),
                    session(signals=['invented'])):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                route(bad)


if __name__ == '__main__':
    unittest.main()
