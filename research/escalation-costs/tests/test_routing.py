import itertools
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from routing import choose_routes, rule1


def features(**changes):
    result = dict(delivery_format_failure=False, current_execution_failure=False,
                  unresolved_controller_rejection=False, model_call_count=3,
                  prior_tool_failure_count=0, controller_rejection_count=0)
    return dict(result, **changes)


def verdict(source='supported', answer='supported'):
    result = dict(source_agreement=source, answer_support=answer, evidence=[], reason='invented',
                  ambiguities=[], contract_amendments=[], verification_limits=[])
    for axis in ('source_agreement', 'answer_support'):
        if result[axis] == 'contradicted':
            result['evidence'].append(dict(axis=axis, source_locator='invented source location',
                source_excerpt='invented source', candidate_locator='invented trace location',
                candidate_excerpt='invented trace', relation='invented conflict'))
    return result


SELF = dict(escalate=False, confidence_correct=99, reason='invented')


class RoutingTests(unittest.TestCase):
    def test_all_axis_pairs(self):
        for source, answer in itertools.product(('supported', 'contradicted', 'unverified'), repeat=2):
            with self.subTest(source=source, answer=answer):
                result = choose_routes(features(), verdict(source, answer), SELF)
                self.assertEqual(result['narrow'], 'contradicted' in (source, answer) or answer == 'unverified')
                self.assertEqual(result['broad'], (source, answer) != ('supported', 'supported'))
                self.assertFalse(result['rule1'])
                self.assertFalse(result['self_request'])

    def test_rule1_threshold_and_failures(self):
        self.assertFalse(rule1(features(model_call_count=7)))
        for changes in [dict(model_call_count=8), dict(prior_tool_failure_count=1),
                        dict(delivery_format_failure=True), dict(current_execution_failure=True),
                        dict(unresolved_controller_rejection=True)]:
            self.assertTrue(all(choose_routes(features(**changes), verdict(), SELF).values()))
        # A recovered rejection count alone belongs to an earlier extension,
        # not the latest Rule1 predicate.
        self.assertFalse(rule1(features(controller_rejection_count=1)))

    def test_unknown_and_partial_are_never_false_safe(self):
        for f, v, own, hold in [(features(model_call_count=None), verdict(), SELF, False),
                               (features(model_call_count=8), None, SELF, False),
                               (features(), verdict(), None, False),
                               (features(), verdict(), SELF, True)]:
            self.assertTrue(all(x is None for x in choose_routes(f, v, own, operational_hold=hold).values()))

    def test_contradiction_requires_each_axis_anchor(self):
        v = verdict('contradicted', 'contradicted');v['evidence'].pop()
        with self.assertRaises(ValueError):choose_routes(features(), v, SELF)
        v = verdict('contradicted');v['evidence'][0]['source_excerpt'] = ' '
        with self.assertRaises(ValueError):choose_routes(features(), v, SELF)

    def test_schema_bounds_and_confidence_not_routing_threshold(self):
        for count in (-1, 9, True, 3.0):
            with self.assertRaises(ValueError):rule1(features(model_call_count=count))
        with self.assertRaises(ValueError):choose_routes(features(), verdict(), dict(SELF, confidence_correct=True))
        self.assertFalse(choose_routes(features(), verdict(), dict(SELF, confidence_correct=0))['self_request'])
        self.assertTrue(choose_routes(features(), verdict(), dict(SELF, escalate=True))['self_request'])


if __name__ == '__main__':unittest.main()
