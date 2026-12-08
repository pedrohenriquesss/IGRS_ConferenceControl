# Sprint Planning

## 1. Organização do Projeto

O desenvolvimento do projeto ConferenceControl está organizado em dois Sprints, com o objetivo de distribuir o trabalho de forma equilibrada pelos quatro elementos da equipa.

| Sprint | Período | Objetivo principal |
|---|---|---|
| Sprint 1 | Até 10/12/2026 | Preparação, especificação, planeamento, documentação, modelação e implementação inicial |
| Sprint 2 | Até 14/12/2026 | Conclusão da implementação, integração, testes e preparação da entrega final |

A equipa deverá acompanhar regularmente o progresso das tarefas através do GitHub Issues e do Trello.

## 2. Organização da Equipa

A equipa é constituída por quatro elementos.

| Elemento | Responsabilidades principais |
|---|---|
| Elemento 1 | Registo e deregisto SIP, gestão dos utilizadores e respetivos contactos |
| Elemento 2 | Validação do domínio, gestão do estado das salas e pedidos de entrada |
| Elemento 3 | Encaminhamento de chamadas, estabelecimento e terminação de sessões SIP, integração com conferências |
| Elemento 4 | Monitorização, métricas, gNMI, modelo YANG, integração e apoio à documentação e testes |

A distribuição representa as responsabilidades principais, não impedindo que os elementos colaborem em tarefas de outras áreas.

Todos os elementos devem participar na integração, revisão do código e validação das funcionalidades.

## 3. Sprint 1 — Planeamento e Implementação Inicial

### 3.1. Objetivo

Preparar a estrutura técnica e organizacional do projeto, definir os requisitos e a arquitetura, elaborar a documentação e iniciar a implementação das funcionalidades fundamentais.

No final deste Sprint, a equipa deverá conseguir demonstrar o trabalho realizado, apresentar os principais documentos e identificar claramente o trabalho que transita para o Sprint 2.

### 3.2. Tarefas

| Tarefa | Responsável principal | Prioridade |
|---|---|---|
| Consolidar requisitos funcionais e não funcionais | Todos | Alta |
| Criar e organizar Product Backlog | Todos | Alta |
| Criar GitHub Issues e atribuir responsáveis | Todos | Alta |
| Organizar o quadro Trello | Todos | Alta |
| Documentar a arquitetura do sistema | Elemento 3 | Alta |
| Documentar decisões técnicas | Elemento 3 | Média |
| Criar diagramas de arquitetura e sequência | Elementos 2 e 3 | Alta |
| Criar modelo GRL no JUCMnav | Elementos 1 e 4 | Alta |
| Definir plano de testes e casos de teste | Elemento 4, com todos | Alta |
| Definir Definition of Done | Todos | Alta |
| Identificar riscos e dependências | Todos | Média |
| Preparar ambiente de desenvolvimento | Elementos 1 e 3 | Alta |
| Implementar e testar funcionalidades SIP iniciais | Elementos 1, 2 e 3 | Alta |
| Preparar demonstração do Sprint 1 | Todos | Alta |

### 3.3. Resultado esperado

No final do Sprint 1 deverão estar disponíveis:
- Product Backlog completo e organizado.
- Requisitos funcionais e não funcionais documentados.
- Arquitetura e decisões técnicas documentadas.
- Diagramas principais elaborados.
- Modelo GRL criado no JUCMnav.
- Plano de testes e casos de teste definidos.
- Definition of Done estabelecida.
- Riscos e dependências identificados.
- GitHub Issues criadas e atribuídas.
- Trello atualizado.
- Ambiente de desenvolvimento preparado.
- Primeiras funcionalidades implementadas e testadas.
- Demonstração do progresso e planeamento do Sprint 2.

## 4. Sprint 2 — Implementação e Integração

### 4.1. Objetivo

Concluir a implementação das funcionalidades previstas, integrar os componentes, executar os testes e preparar a entrega final do projeto.

### 4.2. Tarefas

| Tarefa | Responsável principal | Prioridade |
|---|---|---|
| Concluir registo e deregisto SIP | Elemento 1 | Alta |
| Concluir gestão dos utilizadores e contactos | Elemento 1 | Alta |
| Implementar gestão das salas de conferência | Elemento 2 | Alta |
| Implementar pedidos e notificações de entrada | Elemento 2 | Alta |
| Implementar aprovação e rejeição através de DTMF | Elementos 2 e 3 | Alta |
| Concluir encaminhamento e terminação de chamadas | Elemento 3 | Alta |
| Integrar os participantes com o servidor de conferência | Elemento 3 | Alta |
| Implementar contabilização das conferências | Elemento 4 | Alta |
| Implementar contabilização das tentativas falhadas | Elemento 4 | Alta |
| Implementar interface gNMI | Elemento 4 | Alta |
| Integrar modelo YANG e armazenamento das métricas | Elemento 4 | Alta |
| Executar testes unitários e funcionais | Todos | Alta |
| Executar testes de integração | Todos | Alta |
| Corrigir erros identificados | Todos | Alta |
| Atualizar documentação técnica | Todos | Média |
| Preparar demonstração final | Todos | Alta |

### 4.3. Resultado esperado

No final do Sprint 2 deverão estar disponíveis:
- Funcionalidades previstas implementadas.
- Componentes integrados.
- Testes executados e resultados registados.
- Problemas identificados corrigidos ou devidamente documentados.
- Métricas e monitorização funcionais.
- Documentação atualizada.
- Demonstração final preparada.
- Repositório organizado e pronto para entrega.

## 5. Acompanhamento do Trabalho

O acompanhamento será realizado através de:
- **GitHub Issues:** registo das tarefas, responsáveis, prioridades e progresso.
- **Trello:** visualização do estado das tarefas e organização dos Sprints.
- **GitHub:** controlo de versões e colaboração no código.
- **Reuniões da equipa:** análise do progresso, dificuldades e próximos passos.

Cada elemento deverá atualizar o estado das suas tarefas e comunicar eventuais impedimentos.

## 6. Gestão de Impedimentos

Sempre que uma tarefa não possa avançar devido a problemas técnicos ou dependências:
1. O impedimento deverá ser comunicado à equipa.
2. Deverá ser registado no Trello ou na Issue correspondente.
3. A equipa deverá avaliar alternativas.
4. A distribuição das tarefas poderá ser ajustada quando necessário.

## 7. Critérios de Sucesso dos Sprints

Um Sprint é considerado bem-sucedido quando:
- Os objetivos definidos foram alcançados ou o trabalho restante está devidamente identificado.
- As tarefas concluídas cumprem a Definition of Done.
- A documentação e o código estão atualizados no repositório.
- Os resultados podem ser demonstrados à equipa e aos docentes.
- Os impedimentos e tarefas pendentes estão identificados e planeados.