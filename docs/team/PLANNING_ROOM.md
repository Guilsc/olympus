# Planning Room

O Hermes Core hospeda uma sala permanente com o identificador olympus-specialists. Os membros são Apollo, Athena, Aphrodite, Hephaestus, Hestia e Prometheus. Zeus governa a admissão. Hermes Olympus seleciona a equipe e coordena as entregas. Ambos ficam fora da lista de participantes da sala.

## Fluxo automático

Com apenas um especialista, a atribuição segue diretamente para a sessão dele. Com dois ou mais, o Olympus consulta a sala pelo ID e confere o nome e os seis perfis. Se a sala estiver ausente ou divergente, a execução sinaliza o problema sem criar uma substituta.

O ID do card de planejamento é o thread_id. Cada rodada apresenta esse ID e os nomes selecionados. A revisão reaproveita o card e recebe um novo identificador de rodada. O contexto vem do registro da iniciativa e das respectivas sessões por perfil. O planejador processa somente os eventos da rodada e a equipe atribuída. A sala é compartilhada e seu histórico permanece visível. Isso não fornece confidencialidade entre leitores da sala. Mensagens avulsas digitadas diretamente no grupo seguem as regras nativas do Hermes.

## Manutenção

A publicação usa o armazenamento SQLite nativo na versão instalada. O lote recria as referências de sequência dentro de uma transação e grava o encerramento junto com as contribuições. Após uma atualização do Hermes, execute tests/test_planning_room.py com o ambiente Python do gateway. Verifique também a continuidade das sessões e as revisões de cards. O teste cria um banco temporário e usa respostas fictícias, sem chamar modelos.
