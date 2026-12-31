"""An impact may follow admission while the decision is still running."""
import hashlib
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from koa_ecosystem_diag.interrepo_core import _load_exchanges
from koa_ecosystem_diag.journeys import evaluate_journeys


class DecisionLifecycle(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.revisions = {'Konnaxion': 'a' * 40, 'Orgo': 'b' * 40}
        self.journey = dict(id='konnaxion-orgo-decision-impact', mode='autonome',
                            nodes=['Konnaxion', 'Orgo', 'Konnaxion'],
                            contract_refs=['governance.decision.execute/1.0.0',
                                           'accountability.impact.publish/1.0.0'])
        start = datetime.now(timezone.utc) - timedelta(minutes=2)
        self.events = {'Konnaxion': [], 'Orgo': []}
        for hop, (source, target) in enumerate(zip(self.journey['nodes'], self.journey['nodes'][1:])):
            common = dict(journey_id=self.journey['id'], correlation_id='case',
                          attempt_id=str(hop), source_repo=source, target_repo=target,
                          source_revision=self.revisions[source], target_revision=self.revisions[target],
                          contract=self.journey['contract_refs'][hop])
            for offset, phase, owner in ((0, 'sent', source), (1, 'received', target), (2, 'response', target)):
                stamp = start + timedelta(seconds=hop * 3 + offset)
                event = dict(common, phase=phase, timestamp=stamp.isoformat())
                if phase == 'response':
                    event.update(status='succeeded' if hop else 'accepted', receipt_id='impact' if hop else 'admission')
                self.events[owner].append(event)
            if not hop:
                for owner in (source, target):
                    self.events[owner].append(dict(common, phase='final', timestamp=(start + timedelta(seconds=10)).isoformat(),
                                                   status='succeeded', receipt_id='completion', acceptance_id='admission'))

    def result(self):
        files = []
        for owner, rows in self.events.items():
            path = self.root / (owner + '.json')
            raw = json.dumps(rows).encode()
            path.write_bytes(raw)
            files.append(dict(owner_repo=owner, path=path.name, mode='autonome', sha256=hashlib.sha256(raw).hexdigest()))
        policy = dict(strict_evidence=True, reference_revisions=self.revisions)
        exchanges, _ = _load_exchanges(self.root, files, None, policy=policy)
        return evaluate_journeys([self.journey], exchanges, [], policy)[0]['status']

    def test_final_after_impact(self):
        self.assertEqual(self.result(), 'EVIDENCE_COMPLETE')

    def test_acceptance_alone_is_incomplete(self):
        for rows in self.events.values():
            rows[:] = [row for row in rows if row['phase'] != 'final']
        self.assertNotEqual(self.result(), 'EVIDENCE_COMPLETE')

    def test_two_owners_required(self):
        self.events['Konnaxion'].pop(1)
        self.assertNotEqual(self.result(), 'EVIDENCE_COMPLETE')

    def test_mismatched_final_is_incomplete(self):
        self.events['Konnaxion'][1]['receipt_id'] = 'other'
        self.assertNotEqual(self.result(), 'EVIDENCE_COMPLETE')

    def test_wrong_admission_is_incomplete(self):
        for rows in self.events.values():
            next(row for row in rows if row['phase'] == 'final')['acceptance_id'] = 'other'
        self.assertNotEqual(self.result(), 'EVIDENCE_COMPLETE')

    def test_ambiguous_final_is_incomplete(self):
        self.events['Orgo'].append(dict(self.events['Orgo'][2], receipt_id='another'))
        self.assertNotEqual(self.result(), 'EVIDENCE_COMPLETE')

    def test_revisions_must_match_both_copies(self):
        self.events['Konnaxion'][1]['target_revision'] = 'c' * 40
        self.assertNotEqual(self.result(), 'EVIDENCE_COMPLETE')

    def test_final_before_admission_is_incomplete(self):
        for rows in self.events.values():
            next(row for row in rows if row['phase'] == 'final')['timestamp'] = self.events['Orgo'][0]['timestamp']
        self.assertNotEqual(self.result(), 'EVIDENCE_COMPLETE')

    def test_impact_before_admission_is_incomplete(self):
        self.events['Orgo'][3]['timestamp'] = self.events['Orgo'][0]['timestamp']
        self.assertNotEqual(self.result(), 'EVIDENCE_COMPLETE')

    def test_failed_or_future_receipt_is_incomplete(self):
        for rows in self.events.values():
            final = next(row for row in rows if row['phase'] == 'final')
            final['status'] = 'failed'
        self.assertNotEqual(self.result(), 'EVIDENCE_COMPLETE')
        for rows in self.events.values():
            final = next(row for row in rows if row['phase'] == 'final')
            final.update(status='succeeded', timestamp='2099-01-01T00:00:00Z')
        self.assertNotEqual(self.result(), 'EVIDENCE_COMPLETE')
