import json
import os
from pathlib import Path
import socket
import tempfile
import threading
import unittest
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from pipelinek_budget import SCHEMA, Service, now, watch


class WireTests(unittest.TestCase):
    def scenario(self, mode):
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / 'service.sock')
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server:
                server.bind(path)
                server.listen(1)
                server.settimeout(.2)
                calls, errors, records = [], [], []
                done = threading.Event()
                def serve():
                    while not done.is_set():
                        try:
                            conn, _ = server.accept()
                        except TimeoutError:
                            continue
                        with conn:
                            try:
                                req = json.loads(conn.makefile('rb').readline())
                                assert req['auth'] == 'private-token' and req['schema'] == SCHEMA
                                op = req['op']
                                calls.append(op)
                                if op == 'version':
                                    result = {'productVersion': 'test-build'}
                                elif op == 'run.cancel':
                                    assert req['runId'] == 'r1'
                                    if mode == 'lost':
                                        continue
                                    result = {'runId': 'r1', 'outcome': 'cancelled', 'terminalAtMs': 42}
                                elif mode == 'success' or 'run.cancel' in calls:
                                    result = {'state': 'terminal', 'attempt': 1, 'at': 42,
                                              'outcome': 'succeeded' if mode == 'success' else 'cancelled'}
                                else:
                                    result = {'state': 'running', 'attempt': 1, 'fencingToken': 7,
                                              'leaseHolder': {'ownerId': 'other' if mode == 'foreign' else 'owner',
                                                              'fencingToken': 7, 'alive': True}}
                                conn.sendall(json.dumps({'schema': SCHEMA, 'kind': 'answer', 'result': result}).encode()+b'\n')
                            except Exception as exc:
                                errors.append(exc)
                thread = threading.Thread(target=serve)
                thread.start()
                start = now()
                packet = {'governor': {'observation': {'elapsedMs': 0, 'deliveryRemainingMs': 200,
                           'checks': [{'id': 'c', 'status': 'RUNNING', 'operationRef': 'pipelinek:r1',
                                       'cancelSafe': True, 'remainingMs': 200}]},
                           'policy': {'validationBudgetMs': 2000, 'deliveryBudgetMs': 3000, 'deliveryReserveMs': 200}},
                          'checkId': 'c', 'runId': 'r1', 'ownerId': 'owner', 'attempt': 1,
                          'fencingToken': 7, 'productVersion': 'test-build', 'clock': {'startedMs': start},
                          'cleanupMs': 300, 'runDeadlineMs': start+2000, 'authorityRef': 'test',
                          'exclusiveRunControl': True, 'socket': path, 'peerUid': os.getuid()}
                def evaluate(_):
                    return {'action': 'CANCEL_CHECKS', 'checkIds': ['c']}
                try:
                    result = watch(packet, Service(path, os.getuid(), 'private-token'), evaluate, records.append)
                finally:
                    done.set()
                    thread.join(2)
                self.assertFalse(errors)
                self.assertNotIn('private-token', json.dumps(records))
                return result, calls, records

    def test_native_cancel_then_durable_terminal(self):
        result, calls, records = self.scenario('cancel')
        self.assertEqual(calls, ['version', 'run.state', 'run.cancel', 'run.state'])
        self.assertEqual(records[0]['action'], 'CANCEL_REQUESTED')
        self.assertEqual(result['action'], 'TERMINAL_OBSERVED')
        self.assertEqual(result['native']['outcome'], 'cancelled')
        self.assertTrue(result['keepReservation'])

    def test_foreign_owner_no_cancel(self):
        result, calls, _ = self.scenario('foreign')
        self.assertEqual(result['action'], 'RECONCILE_OPERATION')
        self.assertNotIn('run.cancel', calls)

    def test_lost_reply_no_retry(self):
        result, calls, _ = self.scenario('lost')
        self.assertEqual(result['action'], 'RECONCILE_OPERATION')
        self.assertTrue(result['cancelRequested'])
        self.assertEqual(calls.count('run.cancel'), 1)

    def test_terminal_success_not_product_pass(self):
        result, calls, _ = self.scenario('success')
        self.assertEqual(result['native']['outcome'], 'succeeded')
        self.assertFalse(result['authorized'])
        self.assertFalse(result['runtimeVerified'])
        self.assertNotIn('run.cancel', calls)


if __name__ == '__main__':
    unittest.main()
