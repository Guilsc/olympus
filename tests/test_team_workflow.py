import json
from pathlib import Path
import unittest


class TeamWorkflowTests(unittest.TestCase):
    def test_olympus_intake_preserves_context_and_targets_zeus_blocked(self):
        from olympus.team_workflow import prepare_intake
        original = {'destination':'olympus', 'event_id':'source-42',
                    'origin':'desktop', 'selected_profile':'olympus-apollo',
                    'request':'Research this business question without publication.',
                    'context':['user-selected project'], 'references':['attachment:source']}
        plan = prepare_intake(original)
        self.assertEqual(plan['assignee'], 'olympus-zeus')
        self.assertEqual(plan['initial_status'], 'blocked')
        self.assertEqual(plan['body']['intake'], original)
        self.assertEqual(plan, prepare_intake(json.loads(json.dumps(original))))
        self.assertEqual(plan['parents'], [])
        with self.assertRaises(ValueError):
            prepare_intake(dict(original, destination='unrelated'))
        with self.assertRaises(ValueError):
            prepare_intake(dict(original, kind='hermes-handoff'))


    def admission(self):
        from olympus.team_workflow import prepare_intake
        plan = prepare_intake({'destination':'olympus','event_id':'event-1',
                              'origin':'desktop','selected_profile':'default',
                              'request':'A bounded document','context':[],'references':[]})
        brief = {'status':'admitted','purpose':'Document','outcome':'Evidence-backed file',
                 'scope':['research'],'out_of_scope':['publication'],'facts':[],
                 'assumptions':[],'questions':[],'constraints':['no paid calls'],
                 'authority':'user requested analysis only','reasons':['bounded'],
                 'deliverable':'a document','acceptance':['cited evidence'],
                 'continuity':'none','delivery_mode':'file_in_olympus',
                 'destination':'docs/deliverables','project_creation_reason':None}
        task = {'id':'t_admission','assignee':'olympus-zeus','status':'done',
                'body':json.dumps(plan['body']),'result':json.dumps(brief)}
        return task, brief

    def test_only_completed_admitted_zeus_card_triggers_hermes(self):
        from olympus.team_workflow import prepare_handoff
        task, brief = self.admission()
        plan = prepare_handoff(task)
        self.assertEqual(plan['assignee'],'olympus-hermes')
        self.assertEqual(plan['parents'],['t_admission'])
        self.assertEqual(plan['body']['admission'],brief)
        self.assertEqual(plan['body']['intake'],json.loads(task['body'])['intake'])
        self.assertEqual(plan['initial_status'],'blocked')
        for patch in [{'status':'blocked'},{'assignee':'olympus-apollo'},
                      {'result':json.dumps(dict(brief,status='rejected'))},
                      {'result':json.dumps(dict(brief,delivery_mode='new_project'))}]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                prepare_handoff(dict(task,**patch))


    def test_native_bridge_is_board_bound_and_reuses_archived_intake(self):
        from olympus.team_workflow import NativeTeam, prepare_intake
        plan = prepare_intake({'destination':'olympus','event_id':'bridge-test',
                              'origin':'test','selected_profile':'default',
                              'request':'Verification only','context':[],'references':[]})
        class Runner:
            def __init__(self):
                self.calls = []
                self.task = None
            def __call__(self, argv, **kwargs):
                self.calls.append(argv)
                assert argv[1:4] == ['kanban','--board','olympus']
                verb = argv[4]
                if verb == 'list':
                    data = [] if self.task is None else [self.task]
                elif verb == 'create':
                    self.task = {'id':'t_fixture','assignee':plan['assignee'],
                                 'status':'blocked','body':kwargs['input'],
                                 'max_retries':1,'max_runtime_seconds':120,
                                 'model_override':None,'provider_override':None}
                    data = self.task
                elif verb == 'show':
                    data = {'task':self.task,'parents':[],'runs':[]}
                else:
                    raise AssertionError(verb)
                return type('Result', (), {'returncode':0,'stdout':json.dumps(data)})()
        runner = Runner()
        bridge = NativeTeam(runner=runner)
        first = bridge.post(plan)
        runner.task['status'] = 'archived'
        second = bridge.post(plan)
        self.assertEqual(first['id'],second['id'])
        self.assertEqual(sum(argv[4]=='create' for argv in runner.calls),1)
        command = next(argv for argv in runner.calls if argv[4]=='create')
        self.assertEqual(command[command.index('--max-retries')+1],'1')
        self.assertIn('--archived',runner.calls[0])


    def test_complete_profile_turn_checks_receipt_and_reads_back_exact_result(self):
        from olympus.team_workflow import NativeTeam
        task,brief=self.admission()
        task=dict(task,status='blocked',result=None)
        calls=[]
        def runner(argv,**kwargs):
            calls.append(argv)
            assert argv[1:4]==['kanban','--board','olympus']
            if argv[4]=='show':
                data={'task':task}
            elif argv[4]=='complete':
                assert '--force' not in argv
                task.update(status='done',result=argv[argv.index('--result')+1])
                data=None
            else:raise AssertionError(argv)
            return type('Result',(),{'returncode':0,'stdout':json.dumps(data)})()
        evidence={'profile':'olympus-zeus','session_id':'native-session','admission_id':'native-admission',
                  'receipt':{'status':'terminal','result':{'completed':True,'api_calls':1,
                             'final_response':json.dumps(brief)}}}
        native=NativeTeam(runner=runner)
        result=native.complete_from_receipt(task['id'],evidence)
        self.assertEqual(json.loads(result['result']),brief)
        native.complete_from_receipt(task['id'],evidence)
        self.assertEqual(sum(c[4]=='complete' for c in calls),1)
        invalid=dict(evidence,profile='olympus-apollo')
        with self.assertRaises(ValueError):native.complete_from_receipt(task['id'],invalid)


    def test_third_reviewed_distinct_same_version_use_triggers_evaluation_only(self):
        from olympus.team_workflow import promotion_due
        records = [{'capability_id':'skill:x','version':'v1','use_id':str(i),
                    'god':'olympus-athena','initiative_id':'oly-'+str(i),
                    'date':'2026-11-20','succeeded':True,'parent_reviewed':True}
                   for i in range(3)]
        self.assertFalse(promotion_due(records[:2],capability='skill:x',version='v1',
                                       god='olympus-athena',today='2026-11-26'))
        self.assertTrue(promotion_due(records,capability='skill:x',version='v1',
                                      god='olympus-athena',today='2026-11-26'))
        self.assertFalse(promotion_due([records[0]]*3,capability='skill:x',version='v1',
                                       god='olympus-athena',today='2026-11-26'))
        for field,value in [('version','v2'),('parent_reviewed',False),('succeeded',False),
                            ('date','2026-01-01'),('date','2026-12-01')]:
            self.assertFalse(promotion_due([dict(r,**{field:value}) for r in records],
                                           capability='skill:x',version='v1',
                                           god='olympus-athena',today='2026-11-26'))


if __name__ == '__main__':
    unittest.main()
