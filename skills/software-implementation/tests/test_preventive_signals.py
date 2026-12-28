import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from affordances import route


def observe(**changes):
    return json.loads((ROOT / 'examples/fast-path.json').read_text()) | changes


class RoutingTests(unittest.TestCase):
    def test_individual_observations(self):
        for lens, signals in {
            'responsibility-analysis': ['new-responsibility', 'unsupported-methods'],
            'semantic-types': ['ambiguous-state', 'mixed-units'],
            'coupling-analysis': ['duplicate-rule', 'order-dependency'],
            'code-lifecycle': ['deprecated-api', 'unused-candidate'],
            'test-economics': ['expensive-test', 'repeated-work']
        }.items():
            for signal in signals:
                with self.subTest(signal=signal):
                    links = route(observe(signals=[signal]))['_links']
                    self.assertEqual([x['id'] for x in links], ['preventive-review', lens])
                    self.assertEqual(links[1]['matched_signals'], [signal])

    def test_one_signal_can_select_two_lenses_without_duplicate_reads(self):
        obs = json.loads((ROOT / 'examples/preventive-signals.json').read_text())
        result = route(obs)
        self.assertEqual(result, route(obs | {'signals': list(reversed(obs['signals']))}))
        self.assertEqual([x['id'] for x in result['_links']],
                         ['preventive-review', 'coupling-analysis', 'test-economics'])
        self.assertEqual(result['_links'][1]['matched_signals'], sorted(obs['signals']))
        self.assertTrue(all(x['rel']=='read-lens' for x in result['_links']))

    def test_clear_and_resumed_work(self):
        for intent in ('feature', 'contract', 'bug', 'refactor'):
            for mode in ('worker', 'autonomous'):
                for change in ('not-started', 'in-progress'):
                    state = observe(intent=intent, mode=mode, change=change, signals=['mixed-units'])
                    self.assertEqual(route(state)['_links'][1]['id'], 'semantic-types')
                    self.assertEqual(route(state | {'placement': 'extend'})['_links'], [])

    def test_no_escalation_or_interference(self):
        for change in ({'authority':'unknown'}, {'budget':'exhausted'}, {'operation':'adoptable'},
                       {'context':'missing'}, {'change':'candidate'}, {'intent':'review'},
                       {'intent':'delivery'}, {'intent':'design'}, {'need':'comprehension'},
                       {'placement':'out-of-scope'}):
            self.assertEqual(route(observe(**change)), route(observe(signals=['duplicate-rule'], **change)))
        for signals in (['unknown'], ['duplicate-rule']*2, [None]):
            with self.assertRaises(ValueError):
                route(observe(signals=signals))
