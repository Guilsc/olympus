import unittest
from olympus.chat_intent import intent


class IntentTest(unittest.TestCase):
    def test_profile_request_and_pdf_followup_keep_one_intake(self):
        work = dict(id='one',phase='done',version='v',delivery={'state':'sent'})
        for prefix in ('Olympus initiative:', 'Iniciativa Olympus:'):
            self.assertEqual(intent(prefix+' Build a personal profile page', []),('new',None,None))
            self.assertEqual(intent(prefix, []),('ambiguous','clarify',None))
        for message in ('Make a pdf version', 'Faça uma versão em PDF', 'Gere também o PDF'):
            self.assertEqual(intent(message,[work]), ('adjust','one','v'))
            self.assertEqual(intent(message,[work,dict(work,id='two')]),('ambiguous','clarify',None))
            self.assertEqual(intent(message,[]),('ambiguous','clarify',None))
        self.assertEqual(intent('Novo pedido: faça um PDF', [work]), ('new',None,None))

    def test_contract_examples_without_mentions_and_contextual_revisions(self):
        for text in ('Revisar um texto do LinkedIn','Pesquisar uma tecnologia','Organizar minha semana',
                     'Avaliar duas arquiteturas','Criar um aplicativo','Criar uma plataforma completa',
                     'Revise um texto do LinkedIn','Review a LinkedIn post','Compare two architectures'):
            with self.subTest(text=text): self.assertEqual(intent(text,[]),('new',None,None))
        work=dict(id='one',phase='done',version='v')
        for text in ('Revise o texto','Revise the draft','Corrija o currículo','Make a PDF version'):
            self.assertEqual(intent(text,[work]),('adjust','one','v'))
        self.assertEqual(intent('Revise outro texto',[work]),('ambiguous','clarify',None))
        self.assertEqual(intent('Novo pedido: revisar outro texto',[work]),('new',None,None))
        self.assertIsNone(intent('Como revisar um texto?',[]))

    def test_natural_language_and_ordinary(self):
        for text in ('Você pode criar um cartaz?', 'Preciso de um relatório sobre vendas',
                     'Write a short story', 'Faça uma capa', 'Gostaria que você criasse um site'):
            self.assertEqual(intent(text,[]),('new',None,None))
        for text in ('Olá','Obrigado','Como funciona o Kanban?','@apollo faça isso'):
            self.assertIsNone(intent(text,[]))

    def test_controls_and_ambiguous_target(self):
        work=dict(id='one',phase='planned',version='v')
        for text,kind in [('Qual o status?','status'),('Aprovo','approve'),('Continue','resume'),
                          ('Rejeito','reject'),('Ajuste a cor','adjust')]:
            self.assertEqual(intent(text,[work]),(kind,'one','v'))
            self.assertEqual(intent(text,[work,dict(work,id='two')]),('ambiguous','clarify',None))
        self.assertEqual(intent('Aprovo, mas só após conferir as fontes',[work]),('ambiguous','clarify',None))
        self.assertEqual(intent('Faça uma capa',[work]),('ambiguous','clarify',None))
        self.assertEqual(intent('Novo pedido: faça uma capa',[work]),('new',None,None))

    def test_social_questions_and_new_work_do_not_capture_each_other(self):
        waiting=dict(id='q',question={'id':'ask'},phase='question')
        for greeting in ('Bom dia', 'Como vai você?', 'Obrigado!', 'Olá'):
            self.assertIsNone(intent(greeting,[waiting]))
        self.assertEqual(intent('É para estudantes',[waiting]),('answer','q','ask'))
        for text in ('Implemente o processo descrito', 'Por favor, gere um relatório',
                     'Preciso que você organize minha agenda', 'Escreva um guia'):
            self.assertEqual(intent(text,[]),('new',None,None))
            self.assertEqual(intent(text,[waiting]),('ambiguous','clarify',None))
        self.assertEqual(intent('Como está o trabalho?',[waiting]),('status','q',None))
        self.assertIsNone(intent('Como vai?',[]))

    def test_unrelated_status_and_greeting_before_request(self):
        work=dict(id='one',phase='pending')
        for items in ([],[work]):
            for text in ('Como está o tempo hoje?', 'Como vai sua família?', 'Como anda a economia?',
                         'Qual o status do meu voo?', 'Como está você?'):
                self.assertIsNone(intent(text,items),text)
        for text in ('Olá, faça uma capa', 'Boa tarde! Preciso de um guia', 'Hi, please write a report'):
            self.assertEqual(intent(text,[]),('new',None,None),text)
        for text in ('Como vai o pedido?', 'Qual é o status da tarefa?', 'Mostre o andamento'):
            self.assertEqual(intent(text,[work]),('status','one',None),text)
