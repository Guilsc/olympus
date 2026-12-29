import re
def intent(text,items):
    """Only for sessions explicitly enrolled on this owner. No assignee routing by keyword."""
    t=text.casefold().strip().rstrip('!.?')
    if not t or t.startswith(('/','@')): return None
    if re.fullmatch(r'oi|olá|ol[aá],? tudo bem|bom dia|boa tarde|boa noite|obrigad[oa]|valeu|thanks|hello|how are you|como vai(?: você)?|tudo bem',t):
        return None
    t=re.sub(r'^(?:olá|oi|bom dia|boa tarde|boa noite|hi|hello)[,!:.]+\s*','',t)
    active=[i for i in items if i['phase'] not in ('done','cancelled','rejected')]
    questions=[i for i in active if i.get('question')]
    ambiguous=('ambiguous','clarify',None)
    # An explicit initiative is a new submission, even alongside another active one.
    marker=re.match(r'(?:olympus initiative|iniciativa olympus)\s*:\s*',t)
    if marker:
        return ('new',None,None) if t[marker.end():].strip() else ambiguous
    # A format-only follow-up must never become an independent project.
    if re.fullmatch(r'(?:(?:please )?(?:make|create|generate) (?:a )?pdf version|'
                    r'(?:faça|gere|crie) (?:também )?(?:(?:uma |a )?versão em |o )pdf)',t):
        if len(items)!=1 or questions: return ambiguous
        item=items[0]
        if item['phase'] not in ('pending','admitted','planned','review','paused','done','adjustment'): return ambiguous
        return 'adjust',item['id'],item.get('version')
    # A review can be a standalone request or an edit to the current result.
    if re.match(r'(?:revise|revisar|review) (?:outro|outra|another)\b',t) and items:
        return ambiguous
    if not items and re.match(r'revise (?:um|uma|a|an)\s+\S',t):
        return 'new',None,None
    work=r'(?:trabalho|tarefa|pedido|projeto|iniciativa|card|entrega|plano)' ''
    status=(rf'(?:(?:(?:qual (?:é )?o |mostre o )?(?:status|andamento)(?: (?:do|da) {work})?)'
            rf'|como (?:vai|está|anda) (?:o|a) {work}|show status)$')
    for action,pattern in (('status',status),
                           ('approve',r'aprovo|aprovado|approve'),('reject',r'rejeito(?: e reiniciar| e recomeçar)?|rejeitar e reiniciar|rejeitado|reject(?: and restart)?'),
                           ('resume',r'retome|retomar|resume|continue'),('pause',r'pause|pausar'),
                           ('cancel',r'cancele|cancelar|cancel'),('adjust',r'ajuste|corrija|revise|altere|change|adjust|request changes')):
        if re.match('(?:'+pattern+r')\b',t):
            if action not in ('status','adjust') and (not re.fullmatch(pattern,t) or text.strip().endswith('?')):
                return ambiguous
            choices=items if action in ('status','adjust') else active
            if len(choices)!=1: return ambiguous
            i=choices[0]
            return action,i['id'],i.get('version')
    explicit=re.match(r'(?:novo pedido|new request)\b',t)
    new=re.match(r'(?:(?:por favor,? |(?:você )?pode |poderia |preciso (?:de |que (?:você )?)?|quero (?:que )?|'
                 r'gostaria que você |please |can you |could you )?'
                 r'(?:crie|criar|criasse|faça|fazer|escreva|elabore|desenvolva|prepare|implemente|implementar|gere|gerar|monte|'
                 r'planeje|pesquise|pesquisar|desenhe|organize|organizar|avalie|avaliar|revisar|entregue|'
                 r'create|make|build|implement|write|design|research|plan|draft|review|compare|evaluate|organize)'
                 r'|(?:preciso de|quero) (?:um|uma) (?:relatório|guia|site|cartaz|roteiro|análise|plano))\b',t)
    if questions and not explicit:
        if len(questions)!=1 or new or text.rstrip().endswith('?'): return ambiguous
        i=questions[0]; return 'answer',i['id'],i['question']['id']
    if explicit or new:
        return ('new',None,None) if explicit or not active else ambiguous
    if re.match(r'(quero|preciso|poderia|vamos|i need|please|sim|não)\b',t): return ambiguous
    return None
