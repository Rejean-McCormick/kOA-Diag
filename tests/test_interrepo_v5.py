# -*- coding: utf-8 -*-
"""Focused regression cases. Run from the tool folder: python -m unittest discover -s tests -v"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from koa_ecosystem_diag.journeys import evaluate_journeys
from koa_ecosystem_diag.interrepo_core import _load_exchanges,_find_local_refs
from koa_ecosystem_diag.framework import Report, campaign_verdict, write_json
from koa_ecosystem_diag.levels import checks
from koa_ecosystem_diag.interrepo_core import inventory_surface
from hashlib import sha256
from koa_ecosystem_diag.api_links import check_links


class JourneyAndBoundaryTests(unittest.TestCase):
    def test_kristal_variant_requires_both_locks_and_every_copy(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / 'qualification-docs/kristal-v6-profiles.json'
            path.parent.mkdir()
            identifier = 'https://kristal.org/schemas/v6/kristal-state.schema.json'
            profiles = []
            repos = {'Kristal-Framework': 'fw', 'Interaction-Kernel': 'ik'}
            for name, directory in repos.items():
                filename = ('schemas/v6/kristal-state.schema.json' if directory == 'fw'
                            else 'locks/kristal-v6.0.0-upstream/schemas/kristal-state.schema.json')
                source = root / directory / filename
                source.parent.mkdir(parents=True)
                source.write_text('{}' if directory == 'fw' else '{"type":"object"}', encoding='utf8')
                digest = sha256(source.read_bytes()).hexdigest()
                pin = 'sha256:' + digest
                lock = ({'format': 'kristal.compatibility-lock/v11', 'release': '11.0.0-draft.1',
                         'files': [{'path': filename, 'sha256': pin}]} if directory == 'fw' else
                        {'format': 'kristal.consumer-lock/v2', 'version': '6.0.0',
                         'contract_digests': {'schemas/kristal-state.schema.json': pin}})
                write_json(root / directory / 'lock.json', lock)
                profiles.append(dict(repo=name, file=filename, digest=digest, kind='owner',
                                     sha256=pin, lock='lock.json'))
            profiles.append(dict(repo='Reader', file='copy.json', digest=profiles[0]['digest'], kind='copy'))
            write_json(path, dict(identifier=identifier, version='', files=profiles))
            def review(rows):
                return checks._reviewed_schema_profiles(root, identifier, '', rows, root=root, repositories=repos)
            self.assertEqual(review(profiles), profiles)
            self.assertIsNone(review(profiles[:-1]))
            self.assertIsNone(review(profiles[:-1] + [dict(profiles[-1], digest='0'*64)]))
            write_json(root / 'ik/lock.json', {})
            self.assertIsNone(review(profiles))
            write_json(root / 'ik/lock.json', lock)
            source.write_text('{}', encoding='utf8')
            self.assertIsNone(review(profiles))

    def test_schema_profile_review_reopens_when_a_copy_changes(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            review=root/'qualification-docs/schema-profiles.json'
            profiles=[{'repo':'A','file':'a.json','digest':'a'*64,'kind':'owner'},
                      {'repo':'A','file':'copy.json','digest':'a'*64,'kind':'copy'},
                      {'repo':'B','file':'b.json','digest':'b'*64,'kind':'owner'}]
            write_json(review,{'identifier':'summary','version':'2','files':profiles})
            rows=[dict(r) for r in profiles]
            self.assertEqual(checks._reviewed_schema_profiles(root,'summary','2',rows),profiles)
            self.assertIsNone(checks._reviewed_schema_profiles(root,'summary','2',rows[:-1]))
            self.assertIsNone(checks._reviewed_schema_profiles(root,'summary','2',rows+[dict(rows[0])]))
            rows[1]['digest']='c'*64
            self.assertIsNone(checks._reviewed_schema_profiles(root,'summary','2',rows))
            write_json(review,{'identifier':'summary','version':'2','files':rows})
            self.assertIsNone(checks._reviewed_schema_profiles(root,'summary','2',rows))

    def test_scope_notes_leave_real_warnings_intact(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            snapshot = root / 'levels/N01/snapshot.json'
            snapshot.parent.mkdir(parents=True)
            data = {'relations':[{'qualification':'ECHANGE_CORRELE'}],
                    'journeys':[{'id':'test','status':'EVIDENCE_COMPLETE','hops':[]}],
                    'api_calls':[{'status':'ROUTE_CORRESPONDANTE'}],
                    'events':[{'status':'NOM_COMMUN_STATIQUE','channel':'update'}]}
            for level in ('N04','N05','N11','N12'):
                write_json(snapshot,data)
                report = Report({'id':level,'name':level},root,'test')
                getattr(checks,level.lower())({},report,{'run_root':root})
                self.assertEqual(report.data()['verdict'],'PASS')
                self.assertIn('scope_note',report.metrics)
            data['relations'].append({'id':'drift','source':'A','target':'B','qualification':'ECART'})
            data['journeys'][0]['status']='PREUVES_INSUFFISANTES'
            write_json(snapshot,data)
            for level, verdict in [('N11','WARN'),('N12','PARTIAL')]:
                report = Report({'id':level,'name':level},root,'test')
                getattr(checks,level.lower())({},report,{'run_root':root})
                self.assertEqual(report.data()['verdict'],verdict)

    def test_local_review_expires_on_source_change(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            script = root / 'report.py'
            script.write_text("emit('review.csv')\n",encoding='utf8')
            review = {'file':script.name,'repo':'A','kind':'local_event','reason':'CSV writer',
                      'sha256':sha256(script.read_bytes()).hexdigest(),'observations':['review.csv']}
            cfg = {'reviewed_static_calls':[review]}
            self.assertIn('review',inventory_surface('A',root,cfg)['events_pub'][0])
            script.write_text("bus.emit('review.csv')\n",encoding='utf8')
            self.assertNotIn('review',inventory_surface('A',root,cfg)['events_pub'][0])

    def test_https_peer_requires_exact_review_on_both_sides(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            client = root / 'client.ts'
            server = root / 'server.ts'
            client.write_text("import { request } from 'node:https';\n"
                              "request({hostname:'127.0.0.1',port,path:'/scope',method:'POST'});", encoding='utf8')
            server.write_text("import { createServer } from 'node:https';\n"
                              "createServer(req=>{if(req.method!=='POST'||req.url!=='/scope') {deny();return;}});",
                              encoding='utf8')
            declaration = dict(source='A', target='B', method='POST', path='/scope')
            reviews = [dict(repo=name, file=file.name, kind=kind, method='POST', path='/scope',
                            sha256=sha256(file.read_bytes()).hexdigest(), target='B', reason='Reviewed')
                       for name, file, kind in [('A', client, 'https_request'), ('B', server, 'https_handler')]]
            def check():
                config = {'reviewed_static_calls': reviews}
                calls = [dict(call, source=call['repo'], target=call['review']['target'])
                         for call in inventory_surface('A', root, config)['calls']]
                routes = inventory_surface('B', root, config)['routes']
                return check_links([declaration], calls, routes)[0]['status']
            self.assertEqual(check(), 'APPEL_ET_ROUTE_STATIQUES')
            server.write_text('// Changed', encoding='utf8')
            self.assertEqual(check(), 'APPEL_SANS_ROUTE_OBSERVEE')
            client.write_text('// Changed', encoding='utf8')
            self.assertEqual(check(), 'NON_OBSERVE')

    def test_fetch_method_is_not_assumed_for_dynamic_options(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root/'client.js').write_text(
                "fetch('https://example.org/a');\n"
                "fetch('https://example.org/b', {method: 'POST'});\n"
                "fetch('https://example.org/c', options);\n",encoding='utf8')
            calls = inventory_surface('A',root,{})['calls']
            self.assertEqual([c['method'] for c in calls],['GET','POST','UNKNOWN'])

    def test_empty_static_results_need_complete_collection_and_registry(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            snapshot = root / 'levels/N01/snapshot.json'
            snapshot.parent.mkdir(parents=True)
            write_json(root/'registry-snapshot.json',{'relations':[]})
            data = {'summary':{'inventory_repos':1,'present_repos':1},
                    'repositories':[{'repo':'A','exists':True,'scanned_files':1}],
                    'events':[], 'dependencies':[{'target_repo':'','status':'EXTERNE'}]}
            for incomplete in (False,True):
                data['repositories'][0]['truncated']=incomplete
                write_json(snapshot,data)
                for level in ('N05','N06'):
                    report = Report({'id':level,'name':level},root,'test')
                    getattr(checks,level.lower())({},report,{'run_root':root})
                    self.assertEqual(report.data()['verdict'],'PARTIAL' if incomplete else 'PASS')
            data['repositories'][0]['truncated']=False
            write_json(snapshot,data)
            write_json(root/'registry-snapshot.json',{'relations':[{'source_repo':'A','target_repo':'B',
                'protocol':'EVENT','review_status':'APPROVED','observed':False,'event_channel':'update'}]})
            report = Report({'id':'N05','name':'N05'},root,'test')
            checks.n05({},report,{'run_root':root})
            self.assertEqual(report.data()['verdict'],'WARN')

    def _records(self,root,code='200',separate=True,receiver=True,journey='fixture-e2e'):
        data=[]
        for src,tgt,ident in [('Konnaxion','Orgo','req-1'),('Orgo','Konnaxion','req-2')]:
            for phase in ['sent']+(['received'] if receiver else [])+['response']:
                data.append({'correlation_id':ident,'journey_id':journey,
                             'source':src,'target':tgt,'phase':phase,
                             'method':'GET','path':'/boundary','status':code if phase=='response' else ''})
        paths=[]
        if separate:
            for phase in ('sent','received','response'):
                name=f'{phase}.json';(root/name).write_text(json.dumps([r for r in data if r['phase']==phase]),encoding='utf-8');paths.append(name)
        else:
            (root/'combined.json').write_text(json.dumps(data),encoding='utf-8');paths=['combined.json']
        return paths

    def _journey(self,records,root):
        exchanges,_=_load_exchanges(root,records,None)
        return evaluate_journeys([{'id':'fixture-e2e','nodes':['Konnaxion','Orgo','Konnaxion']}],exchanges,[])[0]

    def test_two_independent_hop_transactions_do_not_prove_single_journey(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);result=self._journey(self._records(root),root)
            self.assertEqual(result['status'],'TRANSACTIONS_DISJOINTES')
            self.assertEqual(result['verified_hops'],0)

    def test_no_response_cannot_qualify(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);result=self._journey(self._records(root,code='500'),root)
            self.assertEqual(result['verified_hops'],0)
            self.assertEqual(result['hops'][0]['status'],'REPONSE_NON_VALIDEE')

    def test_missing_receiver_cannot_qualify(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);result=self._journey(self._records(root,receiver=False),root)
            self.assertEqual(result['verified_hops'],0)

    def test_same_export_is_not_independent(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);result=self._journey(self._records(root,separate=False),root)
            self.assertEqual(result['verified_hops'],0)
            self.assertEqual(result['hops'][0]['status'],'SOURCES_NON_INDEPENDANTES')

    def test_wrong_journey_not_falsely_matched(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);result=self._journey(self._records(root,journey='other'),root)
            self.assertEqual(result['verified_hops'],0)

    def test_explicit_api_contract_matches_both_sides_only(self):
        declared=[{'id':'a-to-b','source':'A','target':'B','method':'GET','path':'/status'}]
        calls=[{'source':'A','target':'','method':'GET','path':'/status','evidence':{'file':'client.py'}}]
        routes=[{'repo':'B','method':'GET','path':'/status','evidence':{'file':'server.py'}}]
        good=check_links(declared,calls,routes)
        self.assertEqual(good[0]['status'],'APPEL_ET_ROUTE_STATIQUES')
        self.assertEqual(check_links(declared,calls,[])[0]['status'],'APPEL_SANS_ROUTE_OBSERVEE')
        self.assertEqual(check_links(declared,[],routes)[0]['status'],'ROUTE_SANS_APPEL_OBSERVE')

    def test_external_urn_is_not_a_missing_local_file(self):
        self.assertEqual(_find_local_refs({'properties':{'a':{'$ref':'urn:konstellation:query-spec:0.2'}}}),[])
        self.assertEqual(_find_local_refs({'$ref':'./sibling.schema.json'}),['./sibling.schema.json'])

    def test_required_partial_campaign_verdict_is_partial_not_blocked(self):
        got=campaign_verdict([{'level_id':'N01','verdict':'PARTIAL'},{'level_id':'N02','verdict':'PASS'}],{'N01':True,'N02':True})
        self.assertEqual(got,'PARTIAL')

    def test_missing_required_level_stays_blocked(self):
        got=campaign_verdict([{'level_id':'N01','verdict':'BLOCKED'}],{'N01':True})
        self.assertEqual(got,'BLOCKED')


if __name__=='__main__':unittest.main()
