# HISTÓRICO INTEGRAL EXTRAÍDO — CRONOS / UNIVERSE v1.2 (28/10/2026)

> Transcrição textual e de tabelas na ordem do arquivo original, sem resumo editorial. O `.docx` original anexo ao pacote é a evidência íntegra, inclusive imagens, diagramação e figuras. Este MD é uma cópia textual navegável, não substitui o binário.

- Fonte: `CRONOS_UNIVERSE_v1.2_DRAFT_MISSION_FIRST_ROADMAP.docx`
- SHA-256: `d4a9b7aab13003b479e1266c27075533f6319bbf0240d8e9754b8a75ba590e78`
- Estado do texto original: draft/revisão histórica; afirmações antigas não representam decisões vigentes automaticamente.

---

ARCHITECTURE / GOVERNANCE / EXPERIENCE / OPERATIONS

CRONOS
UNIVERSE

Master Architecture Blueprint  |  v1.2
Consolidated Review Edition

19 de outubro de 2026     •     Documento único de revisão     •     Baseline v1.1 aprovada em 09/10/2026

FIGURA 01  /  Identidade visual proposta: núcleo Orb magenta. Referência conceitual, não captura de produto implementado.

ESTADO: DRAFT v1.2 PARA APROVAÇÃO. A ratificação de 09/10 se aplica à arquitetura v1.1. Nenhuma execução, instalação, mudança de infraestrutura ou implementação Cronos é autorizada por esta edição.

Compilação: Blueprint v1.1 + v1.2 inicial + reconstrução do chat original + imagens fornecidas + diagramas aprovados e arquivo operacional Olympus recuperado.

## Leitura executiva e controle documental

O Cronos Universe é uma arquitetura para conectar sistemas inteligentes independentes por uma experiência comum, mantendo responsabilidades locais e serviços compartilhados. Esta edição não redesenha a baseline: integra o conteúdo disperso, preserva a trilha de decisão e organiza a documentação para revisão.

<!-- Tabela transcrita do DOCX original -->
- Classificação | Interpretação
- APROVADO NA v1.1 | Regra arquitetural ratificada em 09/10/2026; não comprova software executado.
- RECUPERADO | Conteúdo do histórico, logs, documento antigo ou screenshot. Não equivale a nova aprovação.
- VERIFICADO / DATADO | Condição inspecionada nas fontes citadas na data indicada. Não garante o estado atual da VPS.
- PROPOSTO / PENDENTE | Direção de evolução ou decisão ainda não autorizada.

### Índice editorial

<!-- Tabela transcrita do DOCX original -->
- Parte | Conteúdo
- 01–03 | Visão geral, princípios, arquitetura universal, componentes e experiência Cronos
- 04–05 | Galaxy Registry, handoffs, Olympus, Realms e limites do runner
- 06–08 | CuratIA, Mnemosyne, OmniRoute, Runtime Adapters, Capability Registry
- 09–12 | Linguagem visual, observabilidade, segurança, decisões, execução futura
- 13–15 | Proveniência, concordância histórica, galeria integral e glossário

### O que mudou desde a edição inicial da v1.2

Reincorporação das 12 seções recuperadas da conversa original e dos seis ambientes de experiência.

Integração das 16 tabelas estruturadas da primeira edição consolidada, preservando a distinção entre capabilities e bindings.

Incorporação das sete imagens conceituais fornecidas, dos diagramas previamente criados e das duas versões aprovadas.

Mantidos os 14 itens Q01–Q14 ratificados em conjunto na v1.1; O1/O2 e gates técnicos permanecem abertos.

## 01  •  Visão e princípios do universo

Cronos deixou de ser um painel do Olympus. É a interface universal e o ponto de descoberta de sistemas independentes. A soberania das galáxias é a fronteira que organiza toda a proposta.

FIGURA 02  /  Três identidades do universo: Cronos (interface), Olympus (governança da primeira galáxia) e Mnemosyne (conhecimento compartilhado).

<!-- Tabela transcrita do DOCX original -->
- Princípio | Interpretação operacional
- Autonomia | A galáxia decide admission, policies, planejamento, equipes e permissões próprias.
- Interface sem soberania | Cronos apresenta navegação, intake, catálogo e progresso, sem substituir Zeus ou outras autoridades.
- Vocabulário global | Capabilities possuem semântica global, mas ativações, skills, Owners e conectores são locais.
- Memória privada | Knowledge Nebula é independente; publicação requer grants explícitos e rastreabilidade.
- Fatos observáveis | Animação visual não comprova execução; estados precisam de evidência atualizada do runtime.
- Aliases intercambiáveis | Tema grego não altera papéis canônicos, escopos e autorização.

## 02  •  Arquitetura universal de referência

CRONOS reúne sete funções de interface; GALAXIES são sistemas governados de forma autônoma; SHARED INFRASTRUCTURE contém serviços que podem atender múltiplas galáxias sem se tornarem seus proprietários.

FIGURA 03  /  Reconstrução do diagrama orbital originalmente recuperado: Cronos no centro da experiência; Olympus, CuratIA e galáxias futuras como destinos autônomos.

FIGURA 04  /  Topologia universal aprovada para composição: Cronos → galáxias independentes; Mnemosyne, OmniRoute e Adapters como serviços compartilhados.

### Árvore estrutural canônica

CRONOS UNIVERSE
  CRONOS
    Universe Home / Orb
    Conversational Interface
    Intelligent Intake
    Global Capability Registry
    Galaxy Gateway
    Handoff Tracking
    Mission Control
  GALAXIES
    OLYMPUS
      Zeus / Governor → Hermes / Orchestrator
      Domain Owners → Realms → Initiatives
      Planning Rooms (lógica) → Workers / Runtimes (futuro)
    CURATIA
      Independent Governance
      Content Workflows (direção a validar)
      Own Capability Bindings / Execution Environment
    FUTURE GALAXIES
  SHARED INFRASTRUCTURE
    Mnemosyne / Knowledge Nebula
    OmniRoute / Model Policy
    Runtime Adapters

<!-- Tabela transcrita do DOCX original -->
- Componente | Autoridade / responsabilidade | Não é
- Cronos | Interface, intake não vinculante, catálogo global, status autorizado, handoffs mínimos | Supergovernador ou executor universal
- Olympus | Política, planejamento, responsabilidade e execução local autorizada | Submódulo de execução do Cronos
- CuratIA | Galáxia independente com governança, política e bindings próprios; missão de produto deve ser confirmada no seu contrato | Realm do Olympus ou execução sob Zeus/Hermes
- Mnemosyne | Serviço de conhecimento com grants e isolamento | Memória irrestrita ou governo
- OmniRoute | Model routing por política, provider e tier | Autoridade para autorizar ações
- Runtime adapters | Compatibilidade com Hermes/Codex e outros runtimes | Fonte de permissões

Cronos é o universo-level Home. O Mission Control local de Olympus, se mantido, é superfície local e não cria segunda fonte de verdade do universo.

## 03  •  Cronos: experiência, navegação e intake

Cronos recebe o pedido, conserva a intenção, recomenda a galáxia de destino e permite descoberta de capabilities. Informações de outras galáxias só são expostas mediante permissões verificadas por backend.

### As seis áreas oficiais da experiência

<!-- Tabela transcrita do DOCX original -->
- Área de experiência | Propósito | Controle de autoridade
- Universe Home | Orb, conversa, visão de galáxias, notificações | Estado somente por fonte verificada
- Galaxy Space | Contexto e recursos da galáxia selecionada | Metadados e acesso definidos pela galáxia
- Work Surfaces | Boards, iniciativas, Planning Rooms e entregáveis | Olympus/galáxia controla o estado canônico
- Knowledge Nebula | Busca e recuperação em Mnemosyne | Grants e escopo privado por padrão
- Operations | Roster, eventos, logs, saúde e custo | Telemetria identificada; ações sujeitas a política
- Administration | Modelos, integrações, permissões e configurações | Administração não altera a autoridade local

### Sete funções do produto Cronos

<!-- Tabela transcrita do DOCX original -->
- Função | Responsabilidade
- Universe Home / Orb | Home primária e interface de presença, com seleção de galáxia visível.
- Conversational Interface | Intenção original e diálogo universal autorizado.
- Intelligent Intake | Envelope semântico e sugestão não vinculante de destino.
- Global Capability Registry | Vocabulário, visibilidade e descoberta de manifestos de galáxias.
- Galaxy Gateway | Seleção/entrada de um contexto com checagem de escopo.
- Handoff Tracking | Proposta, autorização, aceitação e estado de transferências.
- Mission Control | Visibilidade e relatórios autorizados; não é um executor universal.

FIGURA 05  /  Orb ciano/púrpura como referência de presença conversacional. Material de referência visual fornecido, não artefato do APEX.

### Estados e governança de UI

A Orb pode responder com luz e partículas; indicadores como running, completed, stalled, paused ou degraded só podem aparecer se o runtime fornecer evidência confiável e datada. Navegação 3D deve possuir alternativa 2D/textual e suporte a acessibilidade.

## 04  •  Galaxy Registry e handoffs entre galáxias

Uma galaxy é um sistema ou produto com autoridade independente. Não corresponde necessariamente a um repositório ou workspace: pode conter múltiplos projetos, tenants e recursos com autorização distinta.

<!-- Tabela transcrita do DOCX original -->
- Registro da galáxia | Obrigatório no contrato conceitual
- Identidade | galaxy_id estável, nome de exibição e autoridade declarada
- Manifest | capabilities publicadas, versão, visibilidade e permissões
- Saúde | connection health e estados connected, suspended, retired
- Recursos | metadados com menor privilégio, sem credenciais ou dados privados

### Ciclo de um handoff autorizado

Proposed → Authorized → Offered → Accepted → In progress → Delivered. Declined, Failed e Cancelled são estados alternativos. Cronos rastreia a transferência; a galáxia origem retém a accountability do resultado e a galáxia destino aceita/governa a própria execução.

<!-- Tabela transcrita do DOCX original -->
- Campo de evidência | Finalidade
- handoff_id / request_id | Identificador e correlação do pedido original
- source_galaxy_id / target_galaxy_id | Contextos de origem e destino
- purpose / sanitized refs | Objetivo e referências autorizadas sem duplicação excessiva
- consent_ref / permissions | Comprovação de autorização e propósito
- source_owner / target_acceptor | Quem responde e quem aceita
- status / events / retry history | Auditoria, estado, recusa e retomada

Trocar de galaxy na interface não redireciona uma tarefa em andamento e não aumenta automaticamente permissões. Conectores indisponíveis devem ser apresentados como indisponíveis.

## 05  •  Olympus: governança, Realms e estado observado

Olympus é a primeira galáxia, não um Realm do Cronos. Seu sistema de autoridade pertence aos papéis canônicos governor, orchestrator, domain_owner e futuros workers somente quando aprovados.

FIGURA 06  /  Olympus: representação conceitual da primeira galáxia, organizada em torno de governança e responsabilidade de domínio.

### Papéis canônicos e limites

<!-- Tabela transcrita do DOCX original -->
- Role | Recebe | Produz | Limite explícito
- Zeus / Governor | Pedido, objetivo, restrições e autoridade | proceed / stop / clarify | Não executa nem cria permissões
- Hermes / Orchestrator | Admissão e contratos dos Owners | Plano, Lead Owner, bloqueios, readiness | Não executa trabalho especializado
- Domain Owner | Assignment ready, work_id, contexto mínimo | Saída limitada, riscos e evidência | Sem acesso global, credenciais ou publicação implícita
- Runner / host | Contratos, settings e provider configurado | Validação, dispatch e logs | Recursos do host não autorizam papéis
- Worker | Contrato futuro | Não verificado | Não instanciar por inferência

### Taxonomia dos seis Realms / Owners

<!-- Tabela transcrita do DOCX original -->
- Domain canônico | Alias | Contrato | Runner descrito na recuperação
- professional_delivery | Apollo | Disponível | Despacho implementado
- research_learning | Athena | Disponível | Despacho implementado
- personal_life | Hestia | Disponível | Despacho implementado
- systems_automation | Hephaestus | Disponível | Não habilitado
- experimentation | Prometheus | Disponível | Não habilitado
- creative_media | Aphrodite | Disponível | Não habilitado

Os seis pares são referência contratual. O registro operacional de 19/10 indicava apenas Apollo, Athena e Hestia habilitados para despacho no runner limitado. Outros três Owners possuíam contrato, sem despacho implementado naquele registro.

FIGURA 07  /  Fluxo restrito de Olympus: Intake → Zeus → Hermes → Host/Runner → Owner → evidências. A sequência é lógica; não inventa chamada adicional.

### O que o runner executa versus o que permanece lógico

Relato datado: até três chamadas sequenciais, um item, um Owner, ausência de dependências executáveis; planos fora do subconjunto retornam unsupported_plan.

Zeus: proceed autoriza encaminhamento para planejamento; ações relevantes continuam condicionadas a política e aprovação específica.

Planning Rooms são salas lógicas de colaboração. Não foram demonstradas como instâncias persistentes ou integradas ao Multica.

Os contratos de DRAFT e REVIEW não equivalem a APPROVED ou RELEASED.

A existência de Hermes Desktop/CLI (host externo) não transfere a ele autoridade canônica de Orchestrator.

FIGURA 08  /  Diagrama funcional original do runner, mantido como referência histórica complementar à versão visual aprovada.

### Fotografia operacional e discrepâncias históricas

<!-- Tabela transcrita do DOCX original -->
- Aspecto | Registrado no resíduo | Pendência de validação
- GitHub | PR #5 runner, #6 Athena e #7 Hestia relatados como merged | Conferir HEAD atual ao executar
- VPS workspace | Caminhos antigos /opt/data/workspace/olympus e posterior /opt/workspace/olympus | Inspecionar container correto sem assumir equivalência
- Hermes Desktop | Host externo distinto do Hermes role interno | Validar montagem/configuração atual
- F1 real | Sucesso relatado em PR com record.json na VPS | Não representa execução retestada aqui
- OmniRoute | Caminho Unified Routing relatado | Checar compatibilidade de tiers/adapters quando autorizado
- Mnemosyne | Nenhuma ligação ao runner comprovada | Verificar plugin existente antes de instalar alternativa

## 06  •  CuratIA e galáxias futuras

CuratIA possui governança própria. A baseline original aceita CuratIA como galaxy independente do Olympus; não importa papéis Zeus/Hermes, domínios, políticas ou pastas por herança. O recorte “Content Workflows” é uma diretriz narrativa histórica e requer confirmação nos contratos da CuratIA antes de virar escopo normativo.

<!-- Tabela transcrita do DOCX original -->
- Capacidade de integração | Condição de adoção
- Capability bindings | CuratIA publica seus próprios Owners, workflow, status e policy refs.
- Intelligent intake | Cronos sugere; CuratIA aceita ou recusa independentemente.
- Memória compartilhada | Somente informação autorizada e expressamente disponibilizada.
- Runtime | Adapter só declara operações comprovadas em sua versão.
- Tenant/workspace | Isolamento entre tenants e escopos privados permanece obrigatório.

## 07  •  Mnemosyne: Knowledge Nebula

Mnemosyne é um serviço compartilhado independente, não um papel do Zeus e não uma área interna do Cronos. Armazena conhecimento curado, originado de fontes identificáveis e sujeito a direitos específicos. Ela não substitui o estado canônico das iniciativas.

FIGURA 09  /  Mnemosyne: rede de conhecimento entre galáxias, visualização metafórica; não corresponde a um serviço já instalado.

### Quatro escopos e separação de autoridades

<!-- Tabela transcrita do DOCX original -->
- Camada / escopo | Papel | Política
- Working context | Material temporário por tarefa | Mínimo necessário
- Initiative state | Escopo, owners, status e decisões | Fonte canônica local, não chat
- Logs | Prova histórica por tentativa | Não são memória curada
- universe_shared | Conhecimento promovido | Grant e proveniência explícitos
- galaxy_private | Conhecimento interno | Bloqueado para outras galáxias
- domain_or_realm_private | Conhecimento de domínio | Menor privilégio
- agent_private | Conhecimento do agente | Sem leitura automática de terceiros

A governança do serviço, a propriedade da informação e a curadoria Librarian são autoridades diferentes. O Librarian poderá organizar, deduplicar e identificar contradições, mas não autoaprovar compartilhamento intergaláctico.

### Grants, derivações e revogação

Cada grant deve identificar source ref/versão, proprietário, beneficiário, tenant ou recurso, finalidade, emissão e validade.

Resumos e registros derivados preservam provenance e restrições de TODAS as fontes que contribuíram para aquele conteúdo.

Revogar permissão bloqueia recuperação futura e invalida caches/índices administrados; não promete apagar cópias previamente exportadas.

Hindsight, Obsidian e o plugin de diário do Hermes foram discutidos como possibilidades, não como implementação aprovada da Nebula.

O1: alinhar a visão de memória do Olympus Session 3 e o Mission Control local (Session 6) aos contratos atuais antes de mudar o projeto.

## 08  •  OmniRoute e Runtime Adapters

Roteamento de modelos é um eixo independente de ownership e execução. OmniRoute escolhe provedor/modelo/tier permitido pela política da galaxy; o adapter identifica se um runtime concreto suporta aquela chamada e as ferramentas necessárias.

<!-- Tabela transcrita do DOCX original -->
- Eixo | Questão que responde | Proibido inferir
- Capability | O que precisa acontecer? | Que qualquer agente pode realizar
- Galaxy / Realm | Quem assume o resultado e autoriza? | Que o modelo escolhido manda no trabalho
- OmniRoute | Qual modelo/provedor/tier é permitido? | Fallback fora de política por conveniência
- Runtime Adapter | Que host executa com quais ferramentas? | Credenciais e ferramentas ilimitadas

FIGURA 10  /  Representação visual de nós e ligações: infraestrutura compartilhada e interoperabilidade sob políticas separadas.

O uso de modelos por assinatura não garante disponibilidade idêntica por API ou aplicativo. Incompatibilidade deve resultar em unsupported, failed ou pedido de esclarecimento, sem sucesso sintético.

## 09  •  Registro global das 18 capabilities APEX

O APEX exibia 18 funções heterogêneas. Elas foram classificadas em capabilities, skills, patterns, serviços e conectores, e NÃO viram automaticamente 18 deuses ou 18 agentes do Olympus. O Global Capability Registry publica vocabulário para descoberta; cada galaxy controla a ativação e o binding.

<!-- Tabela transcrita do DOCX original -->
- ID / função APEX | Normalização | Afinidade Olympus candidata | CuratIA / demais galáxias — exemplos, NÃO bindings aprovados
- 01 Chief of Staff | Interaction pattern | Cronos intake; Zeus/Hermes preservados | Intake e orientação local, sem novo agente global
- 02 Memory | Shared service | Mnemosyne com escopos | Conhecimento autorizado e isolado
- 03 Strategist | Planning skill | Hermes + Realm do resultado | Planejamento local condicionado ao propósito da galáxia
- 04 Researcher | Research capability | Athena quando pesquisa é finalidade | Pesquisa local por resultado; owner e fluxo independentes
- 05 Finance | Domain capability | Apollo ou domínio específico aprovado | Financeiro somente com autorização local
- 06 Editor | Editorial skill/outcome | Aphrodite ou Apollo | Edição local, caso a missão da galáxia exija
- 07 Sales | Domain capability | Apollo como hipótese | Vendas apenas se houver domínio e política próprios
- 08 Marketing | Domain workflow | Apollo + Aphrodite colaborativo | Marketing apenas em fluxos locais autorizados
- 09 Operations | Operational capability | Apollo ou Hephaestus | Operação interna definida pela governança local
- 10 Social | Publishing workflow | Aphrodite; Apollo/Hestia conforme resultado | Publicação social sujeita a permissão explícita
- 11 Engineering | Technical outcome | Apollo / Hephaestus / Prometheus | Engenharia técnica sob responsabilidade local
- 12 Design | Visual/product design | Aphrodite ou apoio a Apollo | Design local quando aplicável ao resultado
- 13 Developer | Implementation skill | Apollo / Hephaestus / Prometheus | Implementação técnica somente via owner autorizado
- 14 Analytics | Analytical capability | Athena / Apollo | Analytics com escopo e dados autorizados
- 15 CRM | Connector | Somente ligação aprovada | Conector CRM somente após aprovação local
- 16 Calendar | Connector | Somente ligação aprovada | Conector calendário somente após aprovação local
- 17 Email | Connector | Envio exige permissão elevada | Conector email com escopo restrito; enviar exige autorização
- 18 Drive | Connector | Escrita/compartilhamento controlados | Conector Drive com grants e isolamento próprios

### Publicação global versus implementação local

<!-- Tabela transcrita do DOCX original -->
- Registro global mínimo (conceitual) | Manifest de galáxia (conceitual)
- capability_id, version, kind, purpose | galaxy_id, status, owner/authority
- sensitivity, visibility | applicable_domains, lead_when
- compatibility/version policy | collaborates_when, skill/tool refs
- taxonomia + lifecycle | implementation ref, approved policy refs

Lifecycle semântico: proposed → registered → locally_reviewed → locally_active → deprecated/disabled. Uma proposta não ativa execução; alterações breaking exigem opt-in local. Lead Owner depende do resultado principal, não apenas do rótulo.

Exemplo: Researcher pode ter um binding de pesquisa no Olympus (Athena) e outro independente na CuratIA. Isso é exemplo conceitual, não implementação aprovada em qualquer uma das duas.

## 10  •  Experiência visual, referências e observabilidade

A identidade visual foi reconstruída a partir das imagens originais enviadas nesta conversa. Orb, navegação orbital, mapa cósmico e humanoide de partículas traduzem a visão de produto. Nenhuma referência visual é evidência de integração real.

FIGURA 11  /  Referências de UX: Orb / interface humana em partículas / mapa espacial de galáxias.

### APEX, NEXORA, Multica e Clickcase

<!-- Tabela transcrita do DOCX original -->
- Referência | Uso admitido | Limite
- APEX-UI | Orb, partículas, navegação espacial, 18 labels para normalizar | Backend não adotado; direitos/assets devem ser verificados
- NEXORA | Operações, roster, logs, observabilidade | Não importar executor concorrente
- Multica | Board e issues, piloto opcional | @mention/comment pode disparar execução; não equivale a aprovação
- Cronos UX | Universe Home, Galaxy Space, Work Surfaces, Nebula, Operations, Administration | 3D + alternativa 2D; não fabricar status de runtime

<!-- Tabela transcrita do DOCX original -->
- Referência | Elementos aproveitáveis | Bloqueio de adoção automática
- APEX-UI | Orb, corpo/partículas, universo visual e descoberta | Não transformar 18 labels em 18 Gods ou agentes
- NEXORA / Hermes Agent Mission Control | Roster, logs, documentos, saúde e modelos | Não introduzir executor paralelo ao Hermes
- Multica | Boards, issues e discussão contextual | @mention, comentário ou mudança visual não é aprovação

Clickcase é referência adicional de apresentação de produto e camadas de experiência, especialmente para integrar onboarding, inteligência e ação numa interface coerente. Não é a origem da arquitetura Cronos, nem seu fornecedor escolhido.

### Verdade de estado e fidelidade operacional

<!-- Tabela transcrita do DOCX original -->
- Elemento visual | Fonte que autoriza exibição factual | Comportamento sem evidência
- Agente em execução | Evento atual do runtime com run_id e timestamp | Mostrar desconhecido ou última atividade conhecida
- Tarefa concluída | Resultado persistido e verificado pelo owner/host | Permanecer em draft/review/bloqueado
- Gasto/modelo usado | Dados de billing/roteador associados ao evento | Exibir não confirmado ou estimado com rótulo
- Partículas e orb | Animação de navegação/estado estético | Não alegar atividade operacional apenas pela animação

A presença de partículas, brilho, microinterações e animações deve ser intencionalmente decorativa. Identificar estado running apenas quando houver run_id, timestamp e evento verificável.

## 11  •  Segurança, confiança e fonte de verdade

A segurança exige isolamento forte entre galáxias, tenants, workspaces, roles e recursos. O backend valida identidade, ação, recurso, finalidade, consentimento, expiração e revogação. A seleção de galáxia no UI não é um token de autorização.

<!-- Tabela transcrita do DOCX original -->
- Limite | Regra aplicável
- Cronos → Galaxy | Roteamento consultivo e envio autorizado; gateway não executa trabalho de negócio.
- Zeus → Hermes | Aprovação inicial não autoriza futuros efeitos mutáveis não descritos.
- Hermes → Owner | Trabalho mínimo, ferramentas e contexto permitidos; Owner não aprova a si mesmo.
- Memory → Other galaxy | Permissão específica e proveniência; default é isolamento.
- Multica → Olympus | Comentários/@mentions não podem virar aprovações sem validação.
- OmniRoute → Runtime | Model selection não concede direitos de arquivos, API ou deploy.
- Draft → Published | Lifecycle documental distinto de estado de execução da iniciativa.

### Sistema de registro por domínio

<!-- Tabela transcrita do DOCX original -->
- Informação | Fonte de verdade primária
- Objetivos, escopo, Owners, policy decisions | Olympus para iniciativas Olympus
- Readiness / planejamento | Contratos canônicos de Zeus/Hermes
- Artefatos | Workspace/source aprovado da galaxy
- Logs/run evidence | Runtime executor, linkado por run_id
- Conhecimento curado | Mnemosyne com provenance, não substitui sistemas canônicos
- Board e animações | Projeções; não definem autoridade sem delegação explícita

## 12  •  Registro de decisões, gates e ações

A baseline v1.1 foi aprovada em conjunto em 09/10/2026: Q01–Q14 e esclarecimentos R1/R2/R3. A referência v1.1 é preservada como evidência; consolidação na v1.2 é revisão documental, não migração de escopo ou implantação.

<!-- Tabela transcrita do DOCX original -->
- ID | Decisão / questão | Status
- A01–A08 | Cronos externo, Olympus independente, Mnemosyne, catálogo, OmniRoute, referências | Direções históricas aceitas no v1.1
- Q01–Q14 | 14 resoluções de design validadas em lote em 09/10 | Aprovadas como arquitetura; não execução
- R1–R3 | Clarificações Mnemosyne/segurança no ADR-001 | Ratificadas; controles não implementados
- O1 | Compatibilidade atual com arquitetura Olympus | ABERTO
- O2 | Consolidação de evidências históricas de aprovação | ABERTO
- VG01–VG09 | Validações externas/tecnológicas/licenças | FUTURAS
- NEW-01 | Reconciliar as 12 seções da recuperação compartilhada com o transcript literal, se disponível | 12 seções integradas; histórico literal completo ainda não recuperado
- NEW-02 | Escolher tecnologia/política operacional Mnemosyne | PENDENTE
- NEW-03 | Confirmar bindings reais e Realms ativos | PENDENTE
- NEW-04 | Normalizar Cronos/Kronos e naming público | Nome de trabalho; branding pendente

### Quatorze resoluções históricas ratificadas em conjunto

<!-- Tabela transcrita do DOCX original -->
- ID | Resolução (design aprovado; sem execução)
- Q01 | Home universal do Cronos; Mission Control Olympus, se existir, permanece local e não autoritativo.
- Q02 | Conclusão Olympus é declarada pelo proprietário, seguida de aprovação separada de build Cronos.
- Q03 | Galáxia equivale a sistema/produto governado, possivelmente com múltiplos repositórios/tenants.
- Q04 | Handoffs escopados; origem responsabiliza-se; destino aceita; confirmação humana inicial.
- Q05 | Intake e orientação com dados autorizados; destino ambíguo requer autorização.
- Q06 | Experiência 3D e fidelidade de telemetria; fallback 2D/texto e operações observe-first.
- Q07 | Cronos prepara; Zeus/galáxia valida; preserva pedido intacto distinto de draft consultivo.
- Q08 | Vocabulário global e bindings locais; 18 rótulos devem ser normalizados antes de ativação.
- Q09 | Olympus mantém canon de planning; Multica pode oferecer board sob delegação controlada.
- Q10 | Plan readiness não significa permissão ilimitada para execução; exigem-se controles por ação.
- Q11 | Mnemosyne privada por padrão; grants; Librarian sem publicação autônoma.
- Q12 | OmniRoute decide modelo permitido; adapter executa; incompatibilidade falha de modo seguro.
- Q13 | Autorização backend e política da galáxia receptora; sem privilégios universais automáticos.
- Q14 | Arquitetura fechada não autoriza build; APEX/NEXORA/Multica exigem validação de licença/tecnologia.

### Plano priorizado original da v1.2

<!-- Tabela transcrita do DOCX original -->
- Prioridade | Action item | Critério de conclusão | Estado
- P0 | Usar este único v1.2 como cópia de trabalho; preservar v1.1 histórica | Documento com origem/versão explicitadas | Este artefato
- P0 | Registrar fonte da recuperação compartilhada e buscar apenas lacunas reais | Concordância de 12 seções, link e evidências preservados | Concluído no v1.2; transcript literal pendente
- P1 | Checar estado atual Olympus (HEAD, runner, paths, mounts) | Inventário read-only de código e VPS | Pendente
- P1 | Confirmar Owners e capability bindings locais | Manifest de cada galaxy, versão/policy e owner | Pendente
- P1 | Identificar plugin diário, caminho e ciclo de memória | Nome, versão e teste controlado de recuperação | Pendente
- P2 | Definir autoridade de serviço Mnemosyne e grants | ADR com revogação e derivados | Pendente
- P2 | Validar Multica, NEXORA/APEX e adapters | Gates técnicos/licenças e piloto seguro | Pendente
- P2 | Prosseguir incremento Olympus acordado em separado | Escopo explícito, testes mínimos e PR | Não autorizado por este doc
- P3 | Autorizar implementação Cronos somente após Olympus aceito | Aceite de Olympus + aprovação separada | Não autorizado

### Gates futuros

<!-- Tabela transcrita do DOCX original -->
- Gate | Condição de passagem
- VG01–02 | Conclusão e compatibilidade Olympus Session 3/6 certificadas pela autoridade Olympus.
- VG03 | Manifests e isolamento de tenants comprovados.
- VG04 | Integração Multica demonstra não executar @mentions inadvertidamente.
- VG05 | Mnemosyne: grants, privacidade, revogação e serviço responsável validados.
- VG06 | OmniRoute e runtime compatíveis sob o pool de políticas verificado.
- VG07 | Licenças/marcas/fontes APEX, NEXORA e Multica analisadas.
- VG08 | Controles de deploy, logs, segredos, backup e custos revisados.
- VG09 | Aprovação nova e explícita do proprietário para iniciar implementação Cronos.

## 13  •  Proveniência, evidências e reconciliação

A recuperação operacional ARQUITETURA_DO_UNIVERSO_KRONOS.md dizia não ter localizado a baseline v1.1 na busca original. Posteriormente recuperamos FULL-BLUEPRINT-v1.1.md; logo, a lacuna de documento está resolvida. A conversa recuperada compartilhada expõe 12 seções reconstruídas, não transcrição integral de todos os turnos.

<!-- Tabela transcrita do DOCX original -->
- Fonte | Evidência e aplicação | Confiabilidade
- FULL-BLUEPRINT-v1.1.md | Baseline ratificada 09/10; blocos 00–09, ADR-001, A01–A08, Q01–Q14 e gates | Primária de arquitetura
- ARQUITETURA_DO_UNIVERSO_KRONOS.md | Recuperação v0.1 de 19/10, com leitura de repositório/PRs e limites do runner | Evidência operacional datada
- Recuperar estrutura do Olimpo.txt | Resumo recuperado da arquitetura, imagens e referências | Secundária; confirma contexto
- Recuperação compartilhada da conversa (12 seções) | https://chatgpt.com/s/cx_6ad62f3cda3881919c98701f17403c26 — narrativa recuperada sobre Cronos, Olympus, APEX, Mnemosyne, Multica e NEXORA | Fonte secundária: reconstrução histórica, não transcrição literal integral
- Registro do Work (Pasted text(1).txt) | Log da recuperação em 19/10; identifica investigação e evidências, sem conter o chat original completo | Proveniência técnica; não é decisão de arquitetura

<!-- Tabela transcrita do DOCX original -->
- Seção da recuperação | Neste Blueprint | Resultado
- 1. Visão geral do universo | Seções 1 e 3 | Recuperado: Cronos externo; galáxias autônomas; serviços compartilhados
- 2. Cronos Mission Control | Seções 1, 3, 6 e 8 | Recuperado: orb, intake, navegação e seis áreas
- 3. APEX | Seções 4 e 8 | Recuperado: referências visuais e 18 funções normalizadas
- 4. Olympus | Seções 5 e 6 | Recuperado: Zeus, Hermes, seis contratos de Owner e runner limitado
- 5. 18 capabilities | Seção 4 | Recuperado: índice global + bindings locais
- 6. Mnemosyne | Seção 7 | Recuperado: serviço independente, quatro escopos, Librarian sem grant
- 7. Multica | Seção 8 | Recuperado: candidato de boards e risco de execuções por @mention
- 8. NEXORA | Seção 8 | Recuperado: referência de operações, sem superexecutor
- 9. OmniRoute | Seções 3 e 6 | Recuperado: modelo/provider por política e adapters separados
- 10. Histórico | Seções 2 e 14 | Recuperado: cronologia documental e ratificação v1.1
- 11. Fechado/pendente | Seções 10 e 11 | Recuperado: distinção entre direções aprovadas e validações abertas
- 12. Continuidade | Seções 11 e 12 | Recuperado: Olympus prioritário e gates antes do Cronos

### Fontes primárias e complementares

• FULL-BLUEPRINT-v1.1.md (fonte primária desta consolidação; 09/10/2026)

• ARQUITETURA_DO_UNIVERSO_KRONOS.md (inspeção operacional histórica; 19/10/2026)

• Recuperar estrutura do Olimpo.txt (fragmento da conversa recuperada)

• https://chatgpt.com/s/cx_6ad62f3cda3881919c98701f17403c26

• https://github.com/Guilsc/olympus

• https://github.com/Guilsc/olympus/pull/5

• https://github.com/Guilsc/olympus/pull/6

• https://github.com/Guilsc/olympus/pull/7

• https://github.com/RubenM1990/APEX-UI

• https://github.com/multica-ai/multica

• https://www.clickcase.io/

• https://komputermechanic.com/tutorials/hermes-agent-mission-control-dashboard-3

Fonte de verdade: este Word v1.2 é a cópia consolidada para deliberação; Olympus mantém seu Git e contratos como fonte canônica para implementação local. Mudanças que alterem papéis, autoridade, segurança ou privacidade exigem ADR e aprovação explícita.

## 14  •  Galeria visual: preservação integral das referências

Estas imagens são referências e reconstruções visuais discutidas nesta conversa. Sua inclusão preserva o histórico estético sem transformá-las em requisitos de arquitetura ou ativos licenciados para uso comercial.

FIGURA 12  /  Orb magenta de partículas: identidade da capa em maior detalhe.

FIGURA 13  /  Figura humana de partículas: conceito de interface conversacional e assistência.

FIGURA 14  /  Mapa orbital: inspiração de navegação e visualização espacial.

FIGURA 15  /  Infraestrutura de serviços: redes e clusters computacionais como metáfora visual.

### Arquivo de diagramas: propostas antigas e versões aprovadas

FIGURA 16  /  Diagrama funcional de referência produzido na versão inicial da v1.2.

FIGURA 17  /  Versão de diagrama arquitetural recriada e posteriormente refinada.

FIGURA 18  /  Versão de processo Olympus recriada e posteriormente refinada.

Arquivamos também a alternativa visual final aprovada na seção 2 (topologia) e na seção 5 (runner). Estas imagens têm função documental, não substituem contratos ou logs operacionais.

## 15  •  Glossário e change control

<!-- Tabela transcrita do DOCX original -->
- Termo | Definição operacional
- Capability | Resultado ou função que uma galáxia pode oferecer; identificador semântico global.
- Binding | Implementação local de uma capability com owner, status, escopo e referências de política.
- Domain / Realm | Unidade de responsabilidade e governança interna de uma galáxia.
- Owner / God | Papel responsável pelo resultado atribuído; alias mitológico não é serviço permanente.
- Skill | Procedimento ou competência reutilizável; não é automaticamente agente.
- Connector | Integração autorizada com ferramenta externa; precisa de escopo próprio.
- Runtime Adapter | Ponte compatível com ambiente executável, separada de política e permissão.
- Mnemosyne | Memória durável curada com acesso segmentado; diferente de logs e working context.

### Regras de mudança futura

Correções editoriais exigem registro de origem e data. Mudanças de autoridade, privacidade ou política exigem ADR e nova ratificação. Um binding necessita Owner, escopo, versão, política e testes; qualquer implementação depende de autorização específica.

STATUS FINAL: v1.2 CONSOLIDATED REVIEW DRAFT. A baseline v1.1 continua aprovada; a v1.2 aguarda decisão explícita sobre os acréscimos documentais. Nenhum build do Cronos foi autorizado.

16 | ADENDO DE EVOLUÇÃO DA v1.2

Mission-first Agentic OS  |  Proposta consolidada em 28 de outubro de 2026

CLASSIFICAÇÃO: DRAFT DE DESIGN PARA REVISÃO. Este adendo é a direção mais recente proposta para Cronos Universe e Olympus. Não aprova deployment, alteração de permissões, instalação de serviços, nem substitui automaticamente contratos operacionais existentes.

## 16.1 | Decisão de produto e princípios

Cronos será a interface universal do Agentic OS; Olympus será o centro padrão de novas iniciativas e coordenação de resultados, mas não o executor obrigatório de todas as interações. Galáxias continuam soberanas e podem executar trabalhos locais sem passar pelo Olympus. O usuário escolhe contexto e pode solicitar handoffs autorizados.

A unidade de trabalho rastreável é a missão (Mission); a interface inicia pelo objetivo, não por uma árvore de agentes.

Nem toda missão cria Project. Outputs, Projects, Automations e Galaxies são destinos/lifecycles diferentes, não quatro tipos de agentes.

Uma Galaxy é fronteira de autonomia operacional, políticas e dados; não é pasta, workspace genérico, projeto pequeno ou agrupador de outputs.

Cada missão tem um responsável pelo resultado, autoridade limitada, sucesso verificável, estado persistido e rastro de evidências.

Complexidade sob demanda: usar o menor conjunto de Owners, Workers e ferramentas necessário, sem romper governança.

Cronos não é supergovernador, superorquestrador nem novo agente obrigatório: faz intake consultivo, navegação e visão consolidada mediante autorização.

Experiência do Otto/APEX/Mission Control inspira UX, não determina o runtime, as permissões nem a identidade de agentes.

## 16.2 | Modelo conceitual de entidades

<!-- Tabela transcrita do DOCX original -->
- Entidade | Definição / fonte de verdade | Regra de criação
- Intent | Pedido original, contexto, restrições e destino sugerido; entrada no Cronos | Toda entrada do usuário, quando relevante
- Mission | Objetivo rastreável com estado, owner, autorização, evidências e resultado esperado; fonte canônica na galáxia executora | Quando houver trabalho a acompanhar
- Output | Entregável consumível e versionado, ligado à missão; fonte no workspace autorizado | Quando há artefato final ou parcial
- Project | Continuidade, backlog, evolução, dependências e versões; pertence a um contexto/galáxia | Quando exige manutenção ou múltiplas missões
- Automation | Gatilho, política, agenda, owner, execução e alertas; pertence à galáxia responsável | Quando houver recorrência ou condição
- Galaxy | Sistema independente registrado no Universe; contratos, governança, bindings e autorização próprios | Apenas por promoção explícita
- Realm / Owner | Responsabilidade especializada de um domínio da galáxia; não se confunde com UI Space | Após contrato e aprovação local
- Worker | Executor temporário limitado por tarefa, sob responsabilidade do Owner | Somente mediante necessidade demonstrada

## 16.3 | Três percursos de execução

<!-- Tabela transcrita do DOCX original -->
- Percurso | Entrada | Autoridade e saída
- FAST PATH | Consulta, navegação, leitura ou ação simples já autorizada | Capability/local gateway responde sem criar equipe/projeto; políticas e auditabilidade preservadas.
- GOVERNED PATH | Nova ideia, iniciativa, criação de solução, projeto ou automação | Cronos sugere Olympus por padrão; Zeus faz admission; Hermes planeja e seleciona Owners; resultado pode ser Output, Project, Automation ou proposta de Galaxy.
- GALAXY PATH | Solicitação dentro de galáxia existente, ex.: CuratIA | A galáxia governa e executa localmente. Ajuda de Olympus ocorre por handoff, aceite e permissão específica.

A seleção de galáxia no UI altera apenas o contexto visível e os recursos disponíveis conforme permissões existentes; não transfere missões automaticamente nem concede acesso adicional.

## 16.4 | Separação de responsabilidades

<!-- Tabela transcrita do DOCX original -->
- Componente | Responsável por | Nunca deve
- Cronos | Universe Home, Galaxy Selector, Conversation, Intake consultivo, Mission Control, handoff tracking, descoberta | Executar negócio, autorizar ações por conta própria ou armazenar estado canônico de todas as galáxias.
- Olympus | Admissão e coordenação padrão de novas iniciativas, políticas locais, Planning Rooms e entrega governada | Substituir a governança de CuratIA ou governar toda ação simples.
- Zeus | Decisão proceed/stop/clarify na admissão de iniciativa Olympus | Autorizar implicitamente side-effects futuros ou realizar execução.
- Hermes (Olympus) | Planejar, escolher time mínimo, Lead Owner, dependências e handoff para execução | Substituir Realm Owner ou tornar-se executor universal.
- Realm Owners | Responsabilizar-se pelos resultados especializados, inclusive Hephaestus nas automações Olympus | Executar ações globais sem autorização ou aprovar os próprios privilégios.
- Hermes Core / adapters | Execução, sessões, ferramentas, recuperação, logs e clientes compatíveis | Definir soberania, identidade ou políticas das galáxias.
- Mnemosyne / OmniRoute | Conhecimento com grants / modelos permitidos por política | Conceder autonomia, permissões ou atribuir ownership.

## 16.5 | Projeto, output, automação ou galáxia?

Documento, apresentação, pesquisa ou artefato delimitado: entregar como Output, sem Project compulsório.

Site com código, manutenção, testes e deploy: Project, com Outputs de release; não Galaxy automaticamente.

Aplicativo com operação independente e governança própria (ex.: CuratIA): começar com Project e avaliar promoção a Galaxy.

Monitoramento recorrente: Automation, com owner local, triggers, logs, cancelamento e revisão de permissões.

Se a iniciativa existente requer trabalho de especialista Olympus, utilizar handoff formal sem transferir soberania.

Avaliação de promoção a Galaxy: políticas próprias, ciclo de vida independente, isolamento de usuários/dados, capacidades expostas, workflows próprios e continuidade sem Olympus. A checklist é indicativa; não é pontuação automática de autorização. Exige proposta arquitetural, ADR, validação de segurança e aprovação humana.

## 16.6 | Experiência Cronos / Mission Control

Universe Overview: visão consolidada das galáxias conectadas, atividades e alertas autorizados.

Galaxy Selector: escopo corrente, agentes/teams disponíveis, missões, documentos, automações e operações da galáxia.

Olympus Space: Zeus, Hermes, Realm Owners, Planning Rooms, entregáveis e missões; Workers apenas quando implementados.

CuratIA Space: agentes e workflows próprios, sem dependência automática de Zeus/Hermes.

Mission detail: objetivo, owner, progresso com evidência datada, decisões, bloqueios, aprovações, custo quando verificável, outputs e ações permitidas.

Universe UI pode seguir referências APEX/Orb/Mission Control e Otto, com alternativa acessível 2D; animação estética não equivale a estado real.

17 | ROADMAP EXECUTÁVEL E TODO LIST

Priorização proposta: P0 = necessário para segurança/primeiro fluxo; P1 = próximo incremento valioso; P2 = expansão opcional. Nenhum item está marcado concluído sem verificação atual. Os estados abaixo representam decisões e atividades propostas, não evidência de deploy.

## 17.1 | Fases e gates de saída

<!-- Tabela transcrita do DOCX original -->
- Fase | Objetivo / principais tarefas | Gate para avançar
- R0 · Reconciliação (P0) | Auditar Git atual Olympus, Hermes Core, CuratIA, v1.2, ADRs; confirmar Owners, runner, contratos e evidência de deploy; registrar divergências. | Inventário AS-IS verificado, sem suposições; baseline e pendências aprovadas.
- R1 · Modelo Mission (P0) | Definir contrato mínimo Mission/Intent/Result, owners, IDs, estados, evidência, outputs e policy checks; mapear as três rotas. | Schemas e exemplos aprovados; sem romper contratos existentes.
- R2 · First Useful Flow (P0) | Validar Zeus→Hermes→Realm Owner→Output com uma missão real; testar isolamento e aprovação de efeitos externos. | E2E reproduzível com UAT, logs e resultado verificável.
- R3 · Classificação do destino (P1) | Introduzir heurística não vinculante Output/Project/Automation/Galaxy e criação mínima de Projects; handoff de destino. | Testes para documento, site, produto e recorrência; sem promover Galaxy automaticamente.
- R4 · Reliability & Execution (P1) | Checkpoints, resume, idempotência, timeouts, cancelamento, retry/compensação; delegação Worker se demonstrada. | Restart/crash não duplica side-effects; cancelamento verificável.
- R5 · Capability & Providers (P1) | Bindings, Registry mínimo, MCP, adapters e OmniRoute sob política; medir custo/qualidade. | Permissões e providers verificados; falhas unsupported explícitas.
- R6 · Cronos MVP (P1) | Universe Overview, Galaxy Selector, Olympus/CuratIA Spaces, chat, Missões, Outputs e approvals; UI com dados reais. | Troca de escopo segura; estado de runtime não é fabricado; UX/UAT.
- R7 · Inter-galaxy (P1) | Handoff Proposed→Authorized→Offered→Accepted→In progress→Delivered, recusa/falha/cancelamento; consent e evidence. | Teste bidirecional; nenhum acesso ou roteamento implícito.
- R8 · Knowledge & Operations (P2) | Mnemosyne grants, tracing, métricas, dashboards, automations recorrentes e alertas; política de retenção. | Proveniência, revogação, observabilidade e rollback validados.
- R9 · Galaxy Promotion / Scale (P2) | Gate de promoção de Projects, onboarding de galáxias futuras, mobile, UX avançada e onboarding. | Governança e contratos aprovados separadamente para cada nova Galaxy.

## 17.2 | Backlog rastreável

<!-- Tabela transcrita do DOCX original -->
- ID / prioridade | Tarefa objetiva | Done quando
- OS-001 · P0 | Revisar baseline v1.2 com Olympus repo e Hermes Core atuais | Diferenças e evidências registradas em ADR.
- OS-002 · P0 | Definir estados e contratos Mission, Intent, Outcome, Evidence | Schema versionado + 5 exemplos testados.
- OS-003 · P0 | Definir ownership, autoridade e classificação FAST/GOVERNED/GALAXY | Tabela de decisão + testes de restrição aprovados.
- OS-004 · P0 | Concluir fluxo governado real Olympus | Zeus, Hermes e Owner produzem Output validado com UAT.
- OS-005 · P1 | Projetar Destination Classifier e Project Registry mínimo | Output vs Project vs Automation vs Galaxy sem criação desnecessária.
- OS-006 · P1 | Projetar persistência, resume e idempotência no Hermes Core | Teste falha/restart/cancelamento documentado.
- OS-007 · P1 | Registrar capability manifest e bindings por galáxia | Owner, versão, escopo, status e policy refs definidos.
- OS-008 · P1 | Criar MVP de Cronos com seletor e views reais | Universe, Olympus e CuratIA navegáveis com permissões.
- OS-009 · P1 | Definir e testar handoff entre galáxias | Consentimento, aceite, rastreabilidade, rejeição e rollback.
- OS-010 · P1 | Integrar releases/artefatos ao Mission Detail | Output localizável, versionado e com lifecycle correto.
- OS-011 · P2 | Decidir tecnologia de Mnemosyne e seus grants | ADR e prova de isolamento/revogação.
- OS-012 · P2 | Definir critérios e workflow Project→Galaxy | Promoção apenas com decisão humana e testes de segurança.
- OS-013 · P2 | Avaliar mobile, voz, Orb e UI sofisticada | Prototipagem sem dependência de execução nem status fictício.

## 17.3 | Próximos passos imediatos (ordem sugerida)

R0: reconciliar este documento com a versão mais recente de /opt/workspace/olympus, repositório privado, Hermes Core e configuração CuratIA. Evidenciar o que está realmente instalado versus projeto conceitual.

Resolver O1 e NEW-03 do registro anterior: compatibilidade de Olympus com o desenho Cronos e quais Owners/bindings estão ativos.

Escrever um ADR curto para Mission-first, routing e limites de autoridade; pedir aprovação explícita da nova baseline.

Especificar o menor Mission Contract e as regras de transformação em Output / Project / Automation / proposta de Galaxy.

Executar um piloto read-only ou sandbox de missão Olympus end-to-end, com testes Given/When/Then, UAT e logs.

Somente após os gates anteriores, planejar implementação de Mission Control com Galaxy Selector alimentado por dados verificáveis.

## 17.4 | Decisões pendentes

<!-- Tabela transcrita do DOCX original -->
- Decisão | Proposta atual | Quem valida
- D01 · Entrada padrão | Novas iniciativas via Olympus; consultas simples FAST; trabalhos locais GALAXY | Usuário + ADR
- D02 · Interação direta com Owner | Permitir conversa informativa limitada; side-effects continuam sujeitos à missão e política | Usuário + segurança
- D03 · UX final | Comparar APEX, Otto e Mission Control futuro; consolidar UI sem copiar runtime | Usuário + design
- D04 · Estado global | Cronos apresenta projeções; fontes canônicas ficam nas galáxias | Arquitetura + segurança
- D05 · Limites da galáxia | Promoção excepcional, não confundir com Project ou Space | Usuário + ADR
- D06 · Memória | Mnemosyne como serviço independente; tecnologia e timing diferidos | Decisão futura

## 17.5 | Anti-escopo / guardrails

Não construir um segundo executor universal dentro de Cronos.

Não criar superagente Cronos nem Zeus/Hermes globais por conveniência.

Não criar um Realm/deus por capability ou tipo de artefato.

Não promover Projects a Galaxies automaticamente nem criar uma Galaxy 'miscellaneous'.

Não impor múltiplos agentes quando uma capability autorizada é suficiente.

Não fazer UI virar fonte de verdade; não anunciar execução sem run_id, timestamp e evidência.

Não ligar memória entre galáxias sem grant, finalidade, expiração e proveniência.

Não refatorar VPS, pipelines, auth, produção ou dados existentes sem tarefa, aprovação, plano de rollback e testes.

## 17.6 | Change control desta edição

Este adendo complementa as seções 01–15 da v1.2. Em pontos de conflito conceitual, prevalece como proposta de design mais recente a interpretação mission-first deste adendo, sujeita à ratificação. As decisões históricas aprovadas na v1.1 continuam identificadas como tal; este documento não reclassifica decisões antigas, não comprova implementação e não autoriza ações externas.

Referências de comparação: https://openotto.io | https://github.com/maxtrigify/Otto | https://github.com/Guilsc/olympus
