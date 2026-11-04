# UNIVERSE OS — Arquitetura consolidada v1.2

**Status:** decisão de arquitetura atualizada em 04/11/2026; implementação pendente de auditoria e execução controlada.  
**Ordem de construção:** **1. Olympus → 2. Mission Control → 3. Apex/Kronos**.  
**Fonte operacional inicial:** [Guilsc/olympus](https://github.com/Guilsc/olympus), branch `main`, HEAD observado `32d71ba4e5aea5cc84204dc3d90351c111ff46d8` em 04/11/2026 (UTC). Reconfirmar SHA antes de executar.  
**Complemento executável:** `HERMES_DESKTOP_EXECUTION_PLAN_v1.2.md`.  
**Preservação histórica:** `HISTORICO_INTEGRAL_v1.2_ANTERIOR.md` + documento original `HISTORICO_ORIGINAL_v1.2_2026-10-28.docx`.

> A v1.2 é a definição de produto desejada. Não equivale a funcionalidades instaladas. Este material não autoriza acesso indiscriminado, transferência de credenciais, publicação, alteração destrutiva ou deployment irreversível. Toda execução depende dos gates descritos.

## 0. Guia de leitura e fonte de verdade

- **Parte A:** histórico e evolução das decisões, incluindo divergências entre proposta antiga e orientação atual.
- **Parte B:** arquitetura alvo, contratos, deuses, capacidades, modelos, planning, Kanban, segurança e operação.
- **Parte C:** roadmap sequencial estilo Gantt, checklist, critérios de aceite e testes enxutos.
- **Anexos:** arquivos completos anteriores permanecem separados, sem reescrita ou apagamento. O histórico não deve ser aplicado como instrução operacional vigente.

**Precedência de autoridade:** políticas humanas e lei → autorização explícita do proprietário e políticas de segurança → Constituição canônica Olympus e contratos atuais aprovados → decisões v1.2 aqui documentadas que foram reconciliadas e aprovadas → documentação histórica. Em conflito, registrar ADR e parar a alteração sensível; não sobrescrever silenciosamente o contrato antigo.

## PARTE A — HISTÓRICO E ORIGEM

### 1. Evolução da ideia

**Fundação (setembro/outubro de 2026).** O Olympus começou como arquitetura temática de equipes agênticas, dividida em Governor (Zeus), Orchestrator (Hermes) e Domain Owners; com separação fundamental entre papel canônico, tema/narrativa e instância de runtime. Os oito princípios da Constituição vigente exigem autoridade limitada, ownership único de efeitos mutáveis, complexidade proporcional, chat como interface, distinção entre agent/skill/tool/memory/policy/artifact e execução observável/interruptível.

**Primeiros blocos declarativos.** O GitHub mantém contratos para `governor`, `orchestrator` e seis Domains/Owners, experimentos de validação e evidências históricas. Block 1.5 testou fluxos externos limitados; não criou serviço Olympus persistente. A expansão dos seis realms definiu contratos, não provisionou seis Bots. O Block 2.1 existente propõe um dispatcher síncrono extremamente delimitado e explicitamente informa que **a implementação NÃO está autorizada por aquele plano**. O novo projeto deve reconciliar essa proposta, não fingir que foi executada.

**Universe/Cronos (09–28/10/2026).** Surgiu um universo contendo galáxias, fronteiras, Mnemosyne (memória curada), OmniRoute (modelos), referências APEX, Multica, NEXORA e OpenOtto. A baseline v1.1, referenciada como ratificada em 09/10, documentou as resoluções Q01–Q14. A edição documental v1.2, de 28/10, consolidou conceitos, 18 funções propostas do APEX, handoffs entre galáxias e modelo mission-first. Seu conteúdo completo está preservado nos anexos, inclusive itens de status *design only*, gates e imagens no DOCX original.

**Reavaliação de 04/11/2026.** As discussões deslocaram o foco para um ecossistema modular e uma sequência de implementação realista: Olympus operacional primeiro; Mission Control como cockpit reutilizável depois; Apex/Kronos como intake universal por último. NEXORA deixou de ser referência principal do cockpit; Multica foi descartado como Kanban e como dependência paga. O Kanban nativo do Hermes tornou-se o sistema único de tarefas. Perfis permanentes dos deuses, orquestração central, workers efêmeros quando justificados e independência do modelo passaram a ser regras do desenho.

### 2. Registro de decisões e mudanças em relação ao histórico

| ID | Histórico / alternativa anterior | Decisão atual em 04/11/2026 | Tratamento |
|---|---|---|---|
| D01 | Cronos aparecia como home universal e interface de Mission Control | Kronos será projeto **intake**, independente; Mission Control será projeto UI separado | Supersede a antiga fusão de responsabilidades; manter histórico |
| D02 | Possibilidade de Multica como board | **Somente Kanban nativo Hermes** como execução de tarefas | Descartar Multica da arquitetura ativa |
| D03 | NEXORA como cockpit | **Accordo Starter + especificação Pro** como base do futuro Mission Control | NEXORA permanece apenas como referência histórica |
| D04 | Desenvolvimento conjunto de universo/UI | **Olympus → Mission Control → Kronos** com gates sequenciais | Atualiza cronograma |
| D05 | Skills compartilhadas entre especialistas | **Ownership exclusivo de capacidades de domínio por deus**; solicitação ao Owner, nunca uso cruzado direto | Novo controle obrigatório |
| D06 | Conselho inteiro poderia conversar em todas as iniciativas | Conselho registrado completo, convocação ativa proporcional por Hermes e auditoria de seleção | Evitar custo e ruído |
| D07 | Um modelo por profile | Modelo preferencial por perfil + seleção/override autorizado por tarefa e política de fallback | Independência de fornecedor |
| D08 | Workers como papel futuro/referência | Só implementá-los quando paralelismo demonstrar benefício; owner continua o deus responsável | Gate de complexidade |
| D09 | 18 capabilities do APEX vinculadas a Cronos | Importar como inventário **não executável**, normalizar tipos/owners e ativar somente o necessário | Evita herança total e duplicação |
| D10 | Hermes-Main como ambiente externo | Hermes Core/CLI/Desktop como bootstrap e acesso administrativo; Olympus Hermes como runtime independente | Evitar confusão entre os dois Hermes |
| D11 | Galaxy independente por qualquer solução | Output, Project e Galaxy definidos por ciclo de vida; Galaxy somente com promoção explícita | Impede proliferação |
| D12 | Cronos antes da UI em várias propostas antigas | UI genérica na fase 2; intake universal na fase 3; Olympus expõe API compatível desde fase 1 | Nova precedência |

**Não apagar:** a narrativa literal, tabelas, Q01–Q14, referências visuais, ADRs, gates e notas de aprovação da edição histórica estão preservadas no `HISTORICO_INTEGRAL...md` e no DOCX original. Este quadro só registra o que mudou; não substitui o histórico.

### 3. Reconciliação com o repositório real (AS-IS)

**Constatado no GitHub no HEAD observado:** README declara explicitamente *architectural foundation, not a production agent runtime*. Existem seis contratos de domínio (`professional_delivery`, `research_learning`, `personal_life`, `systems_automation`, `experimentation`, `creative_media`), artefatos de teste offline, documentação de Constituição, orchestrator e governor. O `docs/block-2.1-plan.md` é uma proposta de fluxo local limitada a um Owner e exige aprovação própria. Nenhum runtime persistente, perfil de deus, dispatcher geral, Capability Registry ou Planning Room implantado pode ser inferido do repo. A documentação já define o requisito de *scope gate* (`REQUIRED NOW`, `LIKELY LATER`, `REFERENCE ONLY`, `NOT NEEDED`).

**Não verificado nesta revisão:** estado efetivo da VPS, gateway, perfil de cada bot, plugins habilitados, autenticação de assinatura/API, versões do Hermes, board nativo, MCP, URLs, DNS e ambiente Windows. Todos entram na auditoria inicial somente leitura. **Não marcar como concluído sem evidência.**

**Fontes:** [README](https://github.com/Guilsc/olympus/blob/main/README.md), [Constitution](https://github.com/Guilsc/olympus/blob/main/docs/CONSTITUTION.md), [Architecture](https://github.com/Guilsc/olympus/blob/main/docs/architecture.md), [Block 2.1](https://github.com/Guilsc/olympus/blob/main/docs/block-2.1-plan.md), [Realm Expansion](https://github.com/Guilsc/olympus/blob/main/docs/realm-expansion.md).

## PARTE B — ARQUITETURA ALVO

### 4. Visão geral dos três projetos

```text
                         interfaces de entrada (fases evolutivas)
     Hermes Desktop | Hermes Core/CLI | Telegram | Web | Kanban nativo
                                   |
              (futura porta de intake) APEX / KRONOS [fase 3]
                                   |
                        initiative / command API
                                   v
        +-------------------- OLYMPUS [fase 1] --------------------+
        | Zeus / Governor       Hermes / Orchestrator              |
        | Realm Contract Registry  Capability Registry             |
        | Council Triage       Planning Room (ledger persistente)  |
        | Model Routing Policy  Delegation/Execution Gateway       |
        | Mission Ledger        Hermes Native Kanban adapter       |
        +----------------------------+-----------------------------+
                                     |
             Hermes profiles / custom MCP / approved adapters
                                     |
             Domain Owners -> optional task-bound workers
                                     |
                   Output | Project | Galaxy proposal
                                     |
           MISSION CONTROL [fase 2] (generic UI / adapters)
          rooms, model hub, boards, approvals, observability
```

**Kronos** recebe e normaliza intent, identifica origem/identidade/contexto e repassa para Olympus; não governa nem executa. **Olympus** é fonte canônica de decisões, missão, ownership e orquestração. **Mission Control** consulta estado, apresenta interfaces, recebe comandos do usuário e os submete ao backend; não cria runtime nem autoridade duplicados. **Mnemosyne** é um serviço conceitual de conhecimento, de implementação própria sob demanda; **Custom MCP** fornece adaptadores autorizados; **OmniRoute** pode rotear modelos conforme disponibilidade e política, nunca conceder permissões.

**Fase 1 sem Kronos:** Olympus implementa um endpoint estável de intake ou um adaptador de comando nativo; qualquer canal pode usá-lo. Kronos assume a função universal posteriormente, sem reescrever a API.

**Fase 1 sem Mission Control:** registrar Planning Room como estado e eventos legíveis por CLI/Telegram/Desktop; UI rica só na fase 2.

### 5. Separação formal de papéis e nomes

- `governor` (Zeus): admitir/parar/pedir esclarecimentos e avaliar políticas; não executa trabalho especializado; não aprova sozinho efeitos que requerem humano.
- `orchestrator` (Hermes de Olympus): compreender, classificar, escolher Lead, convocar especialistas, planejar, decompor, orquestrar, acompanhar e consolidar. Diferente de **Hermes Core/Hermes-Main**, que é o host externo.
- `domain_owner`: especialista permanente responsável por um realm, suas capacidades de domínio e evidência de trabalho. Não utiliza skills/tools exclusivas de outro.
- `worker` (quando demonstrado necessário): execução temporária, com tarefa/TTL/permissões limitadas, sob accountability do Owner. Não ganha novo realm, autoridade ou memória durável automática.
- `human`: máxima autorização externa exigida; aprova efeitos sensíveis/publicação/deploy, conforme política.

**Realms declarativos existentes e aliases de tema (confirmar mappings na auditoria):**

| Domain canônico | Owner canônico | Alias do deus |
|---|---|---|
| `professional_delivery` | `professional_delivery_owner` | Apollo |
| `research_learning` | `research_learning_owner` | Athena |
| `personal_life` | `personal_life_owner` | Hestia |
| `systems_automation` | `systems_automation_owner` | Hephaestus |
| `experimentation` | `experimentation_owner` | Prometheus |
| `creative_media` | `creative_media_owner` | Aphrodite |

Os oito participantes conceituais incluem Zeus, Hermes e os seis Owners. Cada um terá, após provisionamento, um Hermes profile permanente: identity/SOUL, contratos, memória segregada, permissions, model defaults e capabilities efetivamente aprovadas. **Perfil permanente não implica processo rodando permanentemente**. Builder/importer ajuda a provisionar, mas nunca inventa papéis fora do Registry.

### 6. Exclusividade de capabilities e segurança entre realms

**Regra constitucional proposta para aprovação e implementação:** um único owner controla cada capability operacional de domínio. Outros agentes podem ver a descrição e pedir sua execução, mas **não recebem a skill/tool e não a chamam diretamente**, mesmo quando a participação seria pequena. O pedido é dirigido ao Hermes, que resolve owner e autorização, e delega ao Owner. O Lead da iniciativa continua responsável pelo resultado maior; cada side-effect tem responsável único. Ex.: Apollo especifica necessidade GitHub; Hermes encaminha a Hephaestus; Hephaestus executa GitHub operation e devolve evidências; Apollo integra.

**Taxonomia:**
- `foundation`: leitura/IPC/memória autorizada, observabilidade, contrato de handoff; pode ser infraestrutura comum sem duplicar responsabilidade de domínio.
- `domain`: procedimentos e operações especializadas sob domínio exclusivo do Owner.
- `privileged`: deploy, secrets, changes destrutivas, publicação e integrações externas; owner + policy + aprovação explícita quando exigida.
- `catalog`: descrição descoberta, não executável sem revisão.

Mecanismo de enforcement: profiles isolados; allowlist explícita por `profile_id`, `capability_id` e `mission_id`; validação no gateway antes do tool-call; segregação de credenciais; auditoria de tentativas negadas; TTL/revogação de grants. **SOUL.md sozinho não é controle de acesso.** Nenhum deus lê segredos de outros realms. Sem permissão comprovada, negar a ação em vez de simular sucesso.

### 7. Capability Registry, Apex inheritance, GitHub e MCP

**Decisão: não fazer herança operacional total, nem esquecer o inventário.** Catalogar permanentemente capabilities candidatas do APEX e de fontes próprias, normalizando `type` (`role`, `skill`, `tool`, `connector`, `model`, `policy`, `knowledge`, `artifact`, `workflow`), `owner`, `version`, `source`, `license`, `risk`, `activation_status` e `required_permissions`.

Fluxo: discovery permanente → classificação/owner aprovado → instalação apenas onde necessário → grants efêmeros por missão → revogação ao terminar → aprendizado curado separado. As 18 funções nomeadas no histórico são **rótulos de proposta**, não 18 skills comprovadas. Inventário real do projeto Apex deve ser auditado quando fonte/código estiver acessível.

**Ordem de descoberta:** skills internas do deus → Hermes Knowledge → lista GitHub dinâmica existente → fontes externas aprovadas. A lista GitHub é índice, não permissão para executar código. Checar licença, código, versionamento, segurança, compatibilidade, risco de supply chain, custo e ownership antes de instalar. Um projeto nunca instala automaticamente apenas por localizar uma skill.

**Custom MCP:** manter como superfície de ferramentas/integração (quando demonstrar necessidade), não repositório único de personalidades, SOULs ou regras. Usar adapters menores com versionamento e allowlists, sem MCP monolítico com privilégios universais. Reaproveitar MCP/Composio conectados somente com grants explícitos. Manifests e schemas versionados; segredos no vault, nunca em Git/Markdown/logs.

### 8. Planejamento, Council e intake direto

**Entrada unificada:** Desktop, Core/CLI, Telegram, cards nativos ou futura API web criam um `initiative_id` idempotente e preservam pedido original, origem, usuário e política; sem Kronos inicialmente, o Olympus recebe diretamente. Pedir diretamente a um deus segue `Realm Boundary Check`: se **100% dentro do seu realm**, pouca complexidade e autorizado, executar localmente com registro mínimo quando aplicável; se tocar outra capacidade de domínio, escalonar para Hermes/Olympus. Zeus avalia gates de governança, não necessariamente participa de todo texto trivial.

**Council Triage:** os oito contratos são consultados como **metadados**, sem gastar oito inferências. Hermes registra por que selecionou Lead e outros deuses. `Planning Room` chama somente os Owners relevantes; conselho completo apenas por conflitos/alto risco/reorganização de realms. Todos os deuses aparecem como disponíveis/standby nos clientes futuros, mas presença não significa fala. Intervenções humanas sempre visíveis e persistidas.

**Planning Room** guarda: mensagem/evento autor+papel+timestamp, motivo de convocação, contributions, perguntas/assunções/risks, blockers, decisões, versão de plano, approvals, handoffs, custo verificado e evidências. Transcrições de LLM não substituem `mission_state`. Rodadas limitadas e encerradas por readiness; sem loop infinito. Nenhum especialista altera identidade do outro ou assume sua skill.

**Lead & destination:** a liderança é do Owner do resultado dominante; tarefas específicas podem ter owners diferentes. Resultado pode ser: `Output` pontual, `Project` com manutenção/roadmap, `Automation` recorrente ou `Galaxy proposal` somente quando houver autonomia operacional e aprovação; classificação não faz criação de galáxia automaticamente.

**Planejamento proporcional:** direto dentro de um realm, multi-realm enxuto, conselho expandido somente quando necessário. Não abrir sala pesada para cada consulta.

### 9. Kanban nativo como único board operacional

**Regra:** nenhuma dependência do Multica; não criar engine de Kanban duplicado. Registrar iniciativas por card de entrada (ex. `triage`), com marcação `source=initiative` para diferenciá-las de tarefas ordinárias. O Olympus valida e converte em `mission`, gera breakdown com `task_id`, `initiative_id`, owner, dependency, acceptance criteria, policy, model route, artifacts. Os estados específicos do Kanban nativo devem ser descobertos na instalação; não assumir endpoints sem verificar versão.

**Evitar loop:** evento de card só inicia intake quando não houver `initiative_id` e `processed_event_id` correspondente; tarefas desdobradas não reabrem o intake. Eventual decomposer nativo só pode ser habilitado depois de prova de compliance com ownership/approval. Kanban é canônico para **estado operacional da tarefa**; Olympus é canônico para missões, decisões, dependências transversais e autorização. Mission Control projeta os dois via adapter, sem novo board.

### 10. Model independence e providers

`God != Model != Runtime`. O deus tem identidade e ownership estáveis; modelos e runtimes são intercambiáveis sob política. Cada profile possui preferências; cada missão pode definir allowlist de providers e policy (`quality`, `balanced`, `cost`); cada task escolhe modelo apropriado e fallback explícito. Override manual prevalece dentro de limites. Registro de fornecedor, versão, credencial disponível (sem expor segredo), quota, preço conhecido, runtime compatível, uso e falhas. Não alegar que Claude/GPT/Codex é melhor sem benchmark controlado.

**Plugins candidatos do próprio Hermes:** Advanced Delegation (rotas por profile; compatibilidade e semântica confirmadas em teste), Agent Importers (inventário/dry-run/normalização antes da adoção) e Claude Subscription DirectSDK (apenas se assinatura/API disponível, recurso experimental e sujeito a termos). Bot Forge/Agent Builder são **ferramentas temporárias de provisionamento**, não nova autoridade sobre identidade. Codex app-server pode ser runtime de execução específico, distinto do orquestrador Hermes. OmniRoute pode ser provider route/abstração, mas a policy reside em Olympus.

**Troca de modelo:** parar no checkpoint entre etapas; persistir handoff, versionar estado, escolher novo modelo, continuar. Nunca prometer troca de um request em execução sem suporte. Subscription não é API ilimitada; auditar o provedor real e o billing/limites antes de automação. Fallback não muda privilégios.

### 11. Memória, segurança e observabilidade

Memória por perfil/realm e por missão; conhecimento curado potencialmente em Mnemosyne com scopes `universal/galaxy/realm/agent`, consentimento e proveniência; sem vazamento entre áreas. Logs/snapshots/audit separados de memória, documentos e artefatos. Mensagens de Telegram/Desktop/Web vinculadas à mesma missão sem duplicação.

**Operação:** VPS-first (`/opt/workspace/olympus` como alvo histórico a validar); Desktop conecta ao gateway remoto autenticado via HTTPS/WSS; Telegram via gateway apropriado; SSH reservado à administração. Local só para desenvolvimento ou contingência com código versionado e snapshots consistentes, um único escritor principal, failover/failback com reconciliação. Não sincronizar SQLite ativo como se fosse arquivo comum. Nunca publicar serviço com `0.0.0.0` ou credencial em frontend sem avaliação de segurança. Backups/restauração testados de modo controlado.

**Governança de alterações:** dry-run, diffs, backups e revogação. Aprovação humana separada para escrita sensível em GitHub, provisionamento, ACL, credenciais, deploy, ações externas/destrutivas. Nenhum projeto ou agente herda a autoridade do usuário implicitamente.

### 12. API mínima de futuro (contratos conceituais, não endpoints comprovados)

`POST /v1/intents` com idempotency key; `GET /v1/initiatives/{id}`; `POST /v1/initiatives/{id}/commands` (convene, replan, approve, cancel); `GET /v1/initiatives/{id}/events` (stream autenticado); `GET /v1/capabilities` (somente catálogo autorizado); `GET /v1/agents`; `GET /v1/model-routes`; `GET /v1/tasks` adapter de Kanban. Schema deve ser versionado antes de implementar, status e erro estruturados; nunca confundir payload do Kanban com autoridade da missão.

Exemplo conceitual:
```json
{
  "initiative_id": "ini_opaque_id",
  "origin": "telegram|desktop|kanban|core|web",
  "requested_via": "profile-id-or-null",
  "objective": "intenção original imutável",
  "policy": {"model_mode":"auto", "allowed_providers":["configured"]},
  "scope": "galaxy-or-olympus"
}
```

### 13. Projetos pós-Olympus

**Mission Control (fase 2)** é um produto genérico, não um frontend hardcoded para deuses. Deve modelar workspaces, agents, teams, rooms, mission, native task board, models, capabilities, approvals, automations e observabilidade com adapters. O pacote Accordo disponível no Library: dois HTML Starter, `Accordo-Starter-Prompts.md` (15 prompts + troubleshooting) e `Accordo-Pro-Prompts-Linux-Server-KomputerMechanic.md` (56 prompts). HTML Starter determina referência visual, Pro determina lista de funcionalidades candidatas. **Não existe HTML Pro adquirido.** Gap analysis detalhado e criação das abas adicionais só na fase 2. Não duplicar backend/agents/tarefas do Hermes; não redistribuir pacotes de prompts/templating sem verificar licença.

**Apex/Kronos (fase 3)** é o Universal Intake Gateway: ingestão de intents, identidade/origem, context normalization, roteamento para Olympus/galaxy via policy e navegação de iniciativas. Não incorpora a UI Mission Control, não reimplementa planejamento/governança nem executa ferramentas especializadas. Os 18 rótulos de capability históricos devem virar inventário normalizado antes da fase 3, com owner Olympus e ativação condicionada.

## PARTE C — ROADMAP E GANTT LÓGICO

### 14. Sequência e gates

```text
Trilha / milestone               P1 Olympus      P2 Mission Control      P3 Apex/Kronos
                                 |-------------->|---------------------->|------------>
Olympus foundation + runtime     ███████████      manutenção/integração    manutenção
Mission Control genérico         definição API    █████████████████       operação
Apex/Kronos universal intake     contrato futuro  contrato futuro         ██████████
```

Este é um **Gantt de dependências sem datas fabricadas**. A fase 2 só inicia depois do gate de aceite da fase 1; fase 3 só inicia depois do gate de aceite da fase 2. Correções/integração podem continuar sem reabrir o escopo anterior.

### 15. Fase 1: Olympus | objetivo: sistema operacional funcional na VPS

Abaixo cada bloco termina com **um conjunto mínimo de testes**, preferencialmente determinísticos, sem chamadas a modelos salvo quando provarem integração real. O runbook especifica comandos e evidências. `☐` é pendência até verificação; não é progresso declarado.

#### OLY-00 — Baseline & safety gate
- [ ] Ler `README`, Constituição, AGENTS.md, contratos, block-2.1, evidências e branch HEAD; auditar repo, status Git, versões Hermes Desktop/CLI/Gateway, VPS e profiles.
- [ ] Registrar AS-IS vs TARGET vs GAP, política de autorização e paths reais sem segredos.
- [ ] Identificar diferença entre Hermes Core (host) e Hermes do Olympus.
- [ ] **Teste mínimo:** integridade offline do repo uma vez (`unittest` existente) e dry-run de config; não executar modelos.

#### OLY-01 — Canonical architecture/ADR
- [ ] Reconciliar o escopo de Block 2.1 (`planning only`) com a nova autorização de implementação, sem apagar histórico/fixtures.
- [ ] Criar ADRs para runtime persistent/dispatch, Realm Ownership, intake/mission ledger, Kanban, model policies e privilégios.
- [ ] Preservar Constituição original; atualizar por proposta aprovada, não reescrever autoridade silenciosamente.
- [ ] **Teste mínimo:** contract/schema lint + revisão de diff, zero modelo.

#### OLY-02 — Profiles & Realm Registry
- [ ] Criar/reutilizar oito profiles permanentes, mapeados para roles canônicos e nomes de tema; separar workspaces/memória e privilégios; registrar SOUL/Agent Contract versionados.
- [ ] Usar provisionamento com dry-run, backup de perfil, sem clonar auth indiscriminadamente; Agent Importers somente audit mode antes de aplicar.
- [ ] **Teste mínimo:** uma checagem estrutural para oito profiles e 1 resposta de identidade por perfil, executada uma vez após configuração final.

#### OLY-03 — Capability Registry & MCP
- [ ] Inventariar capabilities nativas, skills, MCP, Composio e 18 rótulos Apex; normalizar e atribuir owner único, sem distribuir skills entre deuses.
- [ ] Implementar allowlist/enforcement de tool por profile/mission, catálogo GitHub dinâmico read-only e requisitos de aprovação de instalação.
- [ ] **Teste mínimo:** teste determinístico de negação cross-realm e uma execução permitida em sandbox; não fazer varredura de todos os plugins a cada teste.

#### OLY-04 — Dispatch, delegation & model router
- [ ] Fazer host gated dispatch: Zeus → Hermes → Owner, com schemas estritos, trace e reject/clarify.
- [ ] Integrar Advanced Delegation conforme semântica da versão real; escolher profile antes de modelo, model override por tarefa no Kanban quando suportado.
- [ ] Workers só para paralelismo demonstrado, com TTL e permissões menores que Owner.
- [ ] **Teste mínimo:** 1 happy path + 1 denied + 1 fallback/cancel controlado no fim do bloco.

#### OLY-05 — Planning Room & mission persistence
- [ ] Persistir Intent/Mission/Decisions/Room events/Owner/Approvals/Output em storage canônico com idempotência e transições válidas.
- [ ] Council Triage por metadados; participação seletiva; Lead e destino; limitada quantidade de turnos; acesso para revisão humana.
- [ ] **Teste mínimo:** uma missão multi-realm sintética (log/contributions/handoff) + restart/replay sem duplicar ações.

#### OLY-06 — Native Kanban & multi-entry
- [ ] Implementar card de iniciativa no Kanban nativo como trigger, sem loop com subtasks; breakdown com owner exclusivo e acceptance criteria.
- [ ] Entradas Core/Desktop/Telegram via mesma interface, protegidas por identidade e idempotency key; separar gateway remote e Telegram.
- [ ] **Teste mínimo:** criar 1 card, planejar 1 missão, gerar tasks e confirmar no Kanban; 1 entrada alternativa vinculada ao mesmo ID.

#### OLY-07 — Outputs, workflows, hardening & acceptance
- [ ] Entregar Outputs/Projects/Automation e proposta de Galaxy conforme regras; backup, restore, logs, cost attribution, rollback, stop, owner approval.
- [ ] Documentar contrato API/eventos e runbook de contingência local.
- [ ] **Teste mínimo:** 1 missão ponta a ponta com dois realms e evidências; teste de autorização negada; restore smoke-test não destrutivo.
- [ ] Congelar baseline de aceitação e separar suíte completa posterior em `OLYMPUS_TEST_PLAN.md`.

**Gate de saída Fase 1:** 8 perfis corretamente delimitados; fluxo governado real na VPS; 1 iniciativa por card nativo; Planning Room auditável mesmo sem UI; delegation cross-realm e model route verificáveis; API definida; segurança, rollback, logs e autorização demonstrados. Sem falsos sucessos. Tudo com evidências e aprovação humana para mudanças de escopo e efeitos externos.

### 16. Fase 2: Mission Control | início / goal checklist

**Start gate:** Olympus aceite como runtime funcional; API/Events schema versionado e testado. Projeto Git separado, sem duplicar estado.

- [ ] Criar repo independente e incorporar referências da Library com controle de licença e sem redistribuição proibida.
- [ ] Comparar os dois HTMLs Starter e construir a matriz dos 56 prompts Pro vs HTML Starter vs Hermes/Olympus.
- [ ] Implementar UI genérica: Dashboard, Rooms, Agents/Profiles, Missions, Native Kanban, Models, Skills, Approvals, Settings, System/Health, Docs/Files e abas justificadas por uso.
- [ ] Adaptar runtime Olympus/Hermes, não construir outro servidor de agentes nem outro Kanban.
- [ ] Desenvolver Model Hub, filtros de providers, fallback autorizado e inspeção de cada deus e Room.
- [ ] HTTPS, auth, event stream, loading/errors, role-based actions, acessibilidade, backup de configs.
- [ ] Testes ao fim de cada área integrada, no máximo smoke + permissão essencial; teste de regressão mais amplo só no milestone final.

**Goal:** cockpit utilizável por Olympus e por outros projetos via adapter, com dados reais, sem hardcoding de Zeus/Hermes, com uma missão iniciada via UI e visível no Kanban/Telegram.

### 17. Fase 3: Apex/Kronos | início / goal checklist

**Start gate:** Mission Control genérico aceito; Olympus e contratos estáveis. Implementação do intake universal separada da interface.

- [ ] Criar repo Apex/Kronos independente, revisar o APEX compartilhado e inventariar as 18 funções como candidatos (não como skills prontas).
- [ ] Implementar roteamento de intents, identity/origin/auth e Galaxy Registry escopado.
- [ ] Encaminhar todas as origens por contracts idempotentes para Olympus ou galáxia autorizada.
- [ ] Handoffs request/accept/decline/complete; ownership da origem e consentimento do destino.
- [ ] Opções de Output/Project/Automation/Galaxy proposal sem criar galáxias automaticamente.
- [ ] Teste mínimo: múltiplos canais mesma missão sem duplicação, negativa de rota não autorizada, handoff autorizado; regressão ao fim.

**Goal:** intake universal e navegável, com Olympus como plano de inteligência operacional, Mission Control como cockpit genérico e galáxias independente quando autorizadas.

### 18. Política geral de testes e tokens

- Preferir testes de contrato, schema e mock local para cada bloco; **uma bateria curta por funcionalidade** após implementação completa, não testes model-backed por todo subpasso.
- Cada bloco declara `tests_to_run`, `tests_run`, `evidence_path`, `result`, `known_gaps` e `test_cost`; não inventar evidência de sucesso.
- Testes com tokens/modelos apenas para provar identidade, delegação real, side-effects seguros e missão ponta a ponta. Evitar loops, retries automáticos e testes destrutivos.
- Em falha, diagnosticar e corrigir; rerodar apenas o teste que falhou + smoke pertinente; não repetir toda suíte.
- No encerramento Olympus, produzir `OLYMPUS_TEST_PLAN.md` separado, com matriz unit/integration/security/UAT, cenários, custo máximo e critério de release. Aplicar a mesma política às fases 2 e 3, cada qual com seu próprio test plan.

### 19. Definition of Done global, riscos e próximos passos

**DoD:** código versionado, paths reais documentados, role/ownership enforcement testado, estado persistido, logs verificáveis, configs sem segredo, recovery documentado, commits de escopo controlado, aceites explícitos. O cumprimento de docs não equivale a runtime pronto. 

**Riscos:** inconsistência entre mecanismos nativos Hermes e API custom; profile/auth clonado sem isolamento; MCP expondo ferramentas demais; duas instâncias de gateway consumindo mesma missão; assinaturas vs APIs de cobrança; backend duplicado de Kanban; mudança de upstream Hermes; import de skills GitHub sem revisão; divergência VPS/local; acidentes em deploy. Mitigar com baseline, gates, allowlists, staging e rollback.

**Próximo passo autorizado nesta documentação:** executar o runbook de auditoria somente leitura OLY-00 no Hermes Desktop; em seguida produzir plan/diff dos blocos implementáveis. A criação de profiles, mudanças em credenciais, deployments, publicação/merge em GitHub e ações destrutivas demandam aprovação específica no contexto efetivo do host.

## Referências

- Repo: https://github.com/Guilsc/olympus
- Commit observado: https://github.com/Guilsc/olympus/commit/32d71ba4e5aea5cc84204dc3d90351c111ff46d8
- Constituição: https://github.com/Guilsc/olympus/blob/main/docs/CONSTITUTION.md
- Plano anterior Block 2.1: https://github.com/Guilsc/olympus/blob/main/docs/block-2.1-plan.md
- Accordo Pro: `Accordo-Pro-Prompts-Linux-Server-KomputerMechanic.md` (Library, 56 prompts)
- Accordo Starter: `Accordo-Starter-Prompts.md` e dois HTMLs (Library)
- Histórico anterior integral: `HISTORICO_INTEGRAL_v1.2_ANTERIOR.md` e `.docx` anexos.


---

## Addendum v1.2.1 — Plugin provisioning, Telegram-native gods and implementation authorization (2026-11-04)

This addendum supersedes any former interpretation that v1.2 permits only read-only planning. The owner has now **authorized modifying canonical contracts, installing reviewed Hermes plugins and implementing Olympus**. Authorization is bounded to the approved Olympus functional scope, existing authorized workspaces and safe/reversible configuration. It does **not** imply blanket approval for deleting data, modifying unrelated projects, publishing, creating paid resources, transferring credentials, exposing services publicly, or deploying unreviewed code. Repository policies and approval requirements must be reconciled through a documented ADR before implementation; preserve historical evidence unchanged.

### Plugin decisions and installation scope

| Component | Priority | Installed where | Purpose and boundary |
|---|---|---|---|
| Hermes native profiles/Bot Mode | REQUIRED | VPS runtime, surfaced via Desktop | Eight durable identities, isolated state and authorization. Native first. |
| `advanced-delegation` (official) | REQUIRED | Olympus orchestrator profile ONLY | `profile_routes` delegates to owner profiles; no reason to install on every god. Requires Hermes >=0.22.5. |
| `bot-forge` (community) | CONDITIONAL, preferred accelerator | Provisioning/manager profile ONLY | Create missing deities using exact preapproved canonical contracts; disable implicit extra gateways, cron and broad grants; validate Desktop metadata compatibility. Can fall back to native `hermes profile create`. |
| `agent-importers` (official) | CONDITIONAL | Controlled import/staging profile | `--dry-run` to inspect Codex/Claude/Cursor sources; selective import via review, never global skill replication. Requires Hermes >=0.21.6. |
| `hermes-agent-builder` (community) | OPTIONAL | Desktop agent-authoring/profile only | Visual edit/test if SDK and Desktop versions compatible; not a runtime dependency. |
| `claude-subscription-directsdk` (official, experimental) | DEFERRED | Authorized model profile only | Optional once actual Claude CLI/auth/subscription exists, never presumed from OpenAI subscription. |
| `hermes-teammates` | DEFERRED | Evaluate after native delegation/Kanban | Avoid competing team scheduler/board; add only for a demonstrated gap. |

Authoritative plugin guides (always reread current README and resolved pinned commit on deployment day):
- https://hermes-agent.nousresearch.com/docs/plugins/advanced-delegation
- https://hermes-agent.nousresearch.com/docs/plugins/bot-forge
- https://hermes-agent.nousresearch.com/docs/plugins/agent-importers
- https://hermes-agent.nousresearch.com/docs/plugins/hermes-agent-builder
- https://hermes-agent.nousresearch.com/docs/plugins/claude-subscription-directsdk
- https://hermes-agent.nousresearch.com/docs/user-guide/multi-profile-gateways
- https://hermes-agent.nousresearch.com/docs/user-guide/messaging/telegram/

### Telegram participation is a product requirement

Every god **must be reachable through Telegram** while retaining its own SOUL, memory, realm, permitted capabilities and profile context. This does not require creating eight Telegram bot tokens. Default to one existing authorized entry bot with distinct private/group forum threads routed to profiles via `gateway.profile_routes` and multiplexed profile gateway; optional dedicated bot tokens for individual gods only where explicitly requested and separately provisioned. Never allow two pollers to reuse a token; do not clone bot credentials. Validate current Hermes version, Telegram topic eligibility and routing behavior; otherwise use an authenticated router command/mention handled by Olympus, with no illusion of native profile chat isolation. All cross-realm requests still pass through Olympus Hermes; direct within-realm requests may run under policy. Ensure notification reply route, session identity, profile attribution, room/mission links and human approvals are preserved across Desktop and Telegram.

### Authoritative architectural invariants

- The **owner God** is canonical by Domain/Realm; underlying LLM provider, model and execution worker are replaceable. Use task-level model overrides where native and compatible, and an authorized fallback list.
- One domain capability has **one owner and one execution authority**. Other gods cannot call its skill/tool directly even for tiny contributions; they request delegated work via Hermes. Foundation read-only/common mechanisms can be shared only if explicitly classified, with no privileged side effects.
- Global knowledge of capabilities is distinct from profile installation; MCP adapters are centrally cataloged, but execution grants are per-profile and mission-scoped. An API proxy that exposes all tools to every agent defeats the policy and is forbidden.
- Planning is proportional: static Council Triage considers all available realm contracts; only relevant gods take active turns. A God may finish within its realm directly; cross-realm work escalates with traceable decision/contributions.
- One mission can be initiated via native Kanban card, Desktop, Telegram, API or Hermes Core, and results in one canonical `initiative_id`/`mission_id`. Avoid duplicate triggers from subtasks/events.
- The VPS gateway is primary; Windows is read/edit/contingency with approved Git sync and consistent state handoff. No unsafely replicated live databases, no automatic privileged production side effects.
- Phase ordering remains **Olympus → generic Mission Control → Kronos intake**, but v1 contracts describe eventual adapters to avoid coupling. Hermes Core stays an operational break-glass interface after launch.

### Updated gates for execution

OLY-00 baseline audit → OLY-01 ADR and policy reconciliation → OLY-02 profile provisioning/plugins/Telegram design → OLY-03 exclusive capabilities → OLY-04 dispatcher/models/delegation → OLY-05 room/ledger → OLY-06 native board and channels → OLY-07 resilience/UAT. Each feature block ends with only the minimal deterministic checks plus one relevant live smoke when needed; create a separate expanded `OLYMPUS_TEST_PLAN.md` after completing the features. Do not claim an installed plugin, connected provider or operational Telegram Bot until verified at runtime.
