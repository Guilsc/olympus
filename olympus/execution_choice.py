"""Select the executor before admission. No project or model action while undecided."""
import re, time, json, hashlib
from .chat_intent import intent
from .session_delegation import intake_for_viewer
from .session_book import locked

CORE=r'(?:(?:s[oó]|apenas|somente)\s+(?:o\s+)?)?(?:(?:hermes\s*)?core|hermes nativo|sem (?:o )?olympus|projeto [aà] parte)'
OLY=r'(?:iniciativa (?:do |de )?olympus|olympus initiative|@?olympus)'
ASK=('**Quem deve executar este pedido?**\n\n'
     '**1 · Hermes Core** para trabalhar diretamente, sem acionar os deuses.\n\n'
     '**2 · Olympus** para passar por Zeus e delegar aos especialistas. '
     'Pode indicar projeto novo, projeto existente ou arquivo e caminho.\n\n'
     'Responda **Core** ou **Olympus**. O pedido está guardado nesta conversa. Nenhum card foi criado.')
WORK=re.compile(r'^(?:(?:oi|olá|por favor|bom dia|boa tarde|boa noite)[,!. ]+)?(?:(?:você |voce )?(?:pode|poderia|consegue|preciso que|quero que|gostaria que|me ajuda a|vamos) (?:me |você |voce )?)?(?:me )?(?:crie|cria|criar|faça|fazer|implemente|implementar|gerar|gere|monte|montar|escreva|escrever|revise|revisar|analise|analisar|corrija|corrigir|conserte|arrume|arrumar|ajuste|atualize|atualizar|instale|configure|modifique|altere|adicione|inclua|prepare|desenvolva|construa|desenhe|pesquise|redija|organize|teste|avalie|publique|elabore|planeje|produza|quero (?:um|uma|criar|desenvolver|implementar)|preciso (?:de um|de uma|criar|implementar)|build|fix|update|create|implement|write|review|research|add|make|draft|please)\b',re.I)


def explicit(text):
    t=text.strip()
    for pat,val in ((CORE,'core'),(OLY,'olympus')):
        m=re.match(r'^(?:'+pat+r')(?=$|[,:.!\s-])[,.:!\s-]*',t,re.I)
        if m and (val=='core' or ':' in m[0] or ',' in m[0] or 'iniciativa' in m[0].lower() or 'initiative' in m[0].lower() or not t[m.end():] or WORK.match(t[m.end():])):
            return val,t[m.end():].strip()
    if re.search(r'\b(?:s[oó]|apenas|somente) (?:o )?hermes core\b|\bsem (?:usar |acionar )?(?:o )?olympus\b',t,re.I):return 'core',t
    if re.search(r'\b(?:como |uma |nova )iniciativa (?:do )?olympus\b',t,re.I) and not re.search(r'\bn[aã]o\b|\?$',t,re.I):return 'olympus',t
    return None,t


async def dispatch(ref,row,event,owner,root,handle,save):
    async def forward(r):return await handle(ref,r,owner=owner,viewer=True,internal=False,root=root)
    text=row['payload'].get('text','')
    if not isinstance(text,str) or not text.strip() or text.strip().startswith('/'):return None
    incoming=intake_for_viewer(ref,row,owner=owner,viewer=True,internal=False)
    if not incoming:return None
    short=text.strip().casefold().rstrip('.!')
    if short in ('equipe olympus','time olympus'):return await forward(row)
    folder=root/'conversations'/incoming['origin'].split(':')[-1]
    folder.mkdir(parents=True,exist_ok=True,mode=0o700)
    if folder.resolve()!=folder:raise ValueError('Invalid conversation')
    key=hashlib.sha256(incoming['event_id'].encode()).hexdigest()
    def read(p):return json.loads(p.read_text()) if p.exists() else {}
    before=read(folder/'active.json')
    async with locked(folder,'executor-choice') as path:
        receipt=folder/('choice-'+key+'.json')
        state=read(path); decision=read(receipt)
        if decision and decision['text']!=text:raise ValueError('Reused request id')
        if not decision:
            if (folder/(key+'.json')).exists():return await forward(row)
            prior=read(folder/'active.json')
            if (before.get('review_card')!=prior.get('review_card')
                    and (before.get('review_card') or prior.get('review_card'))
                    and re.match(r'^(?:aprovo|aprovado|approve|reject|rejeito|rejeitado|rejeitar|cancel|cancelar|cancele|ajuste|adjust|request changes)\b',short)):
                return 'A versão mudou enquanto a mensagem aguardava. Confira a solução atual antes de decidir.'
            from .internal_review import PRIVATE
            active=prior.get('status')=='awaiting_user_approval' or prior.get('status') in PRIVATE
            mode,task=explicit(text)
            if prior.get('status') in PRIVATE and mode!='core':
                return await forward(row)
            if active and not mode and re.match(r'^(ajuste|adjust|revise|corrija|altere|request changes)\b',short):
                return await forward(row)
            waiting=state.get('pending') and time.time()-state.get('at',0)<86400
            if waiting and short in ('cancelar','cancele','cancel','deixa pra lá'):
                save(path,{});return 'Escolha cancelada. Nenhum card foi criado.'
            if waiting and short in ('1','2','1 core','2 olympus'):
                mode='core' if short[0]=='1' else 'olympus';task=''
            if waiting and re.fullmatch(r'(?:isso (?:é|vai ser) |é |será |quero )?(?:uma )?iniciativa (?:do )?olympus',short):mode,task='olympus',''
            if waiting and re.match(r'^2[ ,:]+',short):mode,task='olympus',re.sub(r'^2[ ,:]+','',text.strip())
            if waiting and mode and (not task or re.match(r'^(?:projeto|arquivo|output|caminho|novo projeto)\b',task,re.I)):
                task=state['pending']+ ('\nEntrega solicitada: '+task if task else '')
            if mode and not task:return 'Qual é o pedido? Envie o texto junto com **Core:** ou **Iniciativa do Olympus:**.'
            if mode=='core' and incoming['selected_profile']!='default':
                return 'Você está no perfil de um deus. Para usar o agente nativo, abra **Hermes Core** e envie **Core:** seguido do pedido. Nenhum card foi criado.'
            if not mode:
                kind=(intent(text,[]) or ('',))[0]
                if active and (kind in ('approve','reject','cancel','adjust','status','resume','pause') or re.match(r'^(?:ajuste|corrija|altere|inclua|adicione|mude|troque|refaça)\b',short)):
                    return await forward(row)
                if kind=='new' or WORK.match(text.strip()) or re.match(r'^(?:preciso de |quero |me ajude a |gostaria de |poderia |pode |você pode |consegue |solicito |necessito |novo projeto |projeto novo )',short) or (kind=='ambiguous' and short.startswith(('quero ','preciso ','vamos '))):
                    if active:return 'Há uma prévia em aberto. Use **ajuste** para revisá-la, **Core:** para um pedido nativo ou outra conversa para uma nova iniciativa.'
                    save(path,dict(pending=text,at=time.time()));save(receipt,dict(text=text,mode='ask'));return ASK
                if waiting:return 'Escolha **Core**, **Olympus** ou **cancelar** para o pedido pendente.'
                if kind or active:return await forward(row)
                return None
            decision=dict(text=text,mode=mode,task=task);save(receipt,decision);save(path,{})
        if decision['mode']=='ask':return ASK
        if decision['mode']=='core':
            if decision['task']!=text:event.text='Pedido para o Hermes Core, sem acionar o Olympus:\n'+decision['task']
            return None
        body='Iniciativa Olympus: '+decision['task']
        return await forward(dict(row,payload=dict(row['payload'],text=body)))
