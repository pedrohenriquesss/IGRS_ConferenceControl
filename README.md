# ConferenceControl 2.0 - Grupo 3

Trabalho prático da unidade curricular de **Inteligência e Gestão de Redes e Serviços (IGRS)** - 2026/2027.

## 1. Descrição do projeto

O ConferenceControl 2.0 consiste no desenvolvimento de um serviço suplementar de telecomunicações baseado em SIP, que permite gerir o registo de utilizadores, estabelecer sessões de voz, controlar o acesso a salas de conferência e monitorizar o funcionamento do serviço.

A implementação utiliza Kamailio com scripts Python através da interface KEMI, complementada por mecanismos de monitorização baseados em gNMI e modelos de dados definidos em YANG.

## 2. Funcionalidades

### 2.1. Gestão de utilizadores SIP

- Registo de utilizadores através de REGISTER.
- Deregisto de utilizadores.
- Atualização da base de dados de registos.
- Validação do domínio autorizado `acme.operador`.
- Rejeição de utilizadores pertencentes a domínios não autorizados.

### 2.2. Gestão de chamadas

- Estabelecimento de sessões de voz através de INVITE.
- Consulta do estado de registo do destinatário.
- Encaminhamento de chamadas para utilizadores registados.
- Tratamento de chamadas destinadas a utilizadores não registados.
- Terminação de sessões através de BYE.

### 2.3. Gestão de salas de conferência

O serviço disponibiliza duas salas de conferência:

| Sala | AoR | Acesso |
|---|---|---|
| Sala comum | `sip:common@acme.operator` | Entrada sem aprovação para utilizadores autorizados |
| Sala de equipa | `sip:team@acme.operator` | Entrada sujeita à aprovação do líder |

O líder da sala de equipa é identificado pelo AoR:

`sip:leadear@acme.operador`

O funcionamento da sala de equipa contempla:

- Abertura da sala pelo líder.
- Rejeição temporária de pedidos quando a sala está fechada.
- Notificação do líder através de SIP MESSAGE.
- Inclusão do AoR do requerente na notificação.
- Aprovação de pedidos através da tecla `#`.
- Rejeição de pedidos através da tecla `*`.
- Encaminhamento dos participantes aprovados para o servidor de conferências.
- Encaminhamento dos pedidos de fim de sessão para o servidor.

Considera-se que o líder é o último participante a abandonar a sala de equipa.

### 2.4. Monitorização

O serviço deve disponibilizar os seguintes indicadores (KPIs):

1. Número total de conferências efetuadas.
2. Número de tentativas de conferência falhadas por indisponibilidade do servidor ou falha da rede.

As métricas devem:

- Ser armazenadas de forma persistente e não persistente.
- Estar disponíveis através de gNMI.
- Ter a sua estrutura definida e documentada em YANG.

## 3. Tecnologias utilizadas

- **SIP** — sinalização e gestão de sessões.
- **Kamailio** — servidor SIP.
- **Python KEMI** — implementação da lógica do serviço.
- **gNMI** — acesso às métricas de monitorização.
- **YANG** — definição da estrutura dos dados de monitorização.
- **Docker** — preparação e execução do ambiente de desenvolvimento, quando aplicável.

## 4. Estrutura do repositório

A organização prevista do projeto é:

    ConferenceControl/
    ├── ambiente/
    │   └── Configuração do ambiente e serviços
    ├── src/
    │   └── Código-fonte Python/KEMI
    ├── database/
    │   └── Esquemas e ficheiros relacionados com armazenamento
    ├── tests/
    │   └── Testes e evidências
    ├── docs/
    │   └── Documentação, diagramas, GRL e modelos YANG
    ├── README.md
    └── .gitignore

A estrutura deve ser ajustada à organização efetiva dos ficheiros do projeto.

## 5. Organização do desenvolvimento

O desenvolvimento é acompanhado através de Scrum, utilizando Trello e GitHub.

### Trello

O Trello é utilizado para gerir:

- Product Backlog.
- Sprint Backlogs.
- User Stories.
- Prioridades e estimativas.
- Distribuição de tarefas pelos elementos da equipa.
- Acompanhamento do estado de desenvolvimento.

### GitHub

O GitHub é utilizado para:

- Armazenar o código-fonte.
- Gerir Issues.
- Registar tarefas e problemas.
- Controlar versões através de commits.
- Rever alterações através de Pull Requests.
- Disponibilizar documentação e evidências.

## 6. Testes e validação

A validação do serviço deve contemplar, pelo menos, os seguintes cenários:

### Registo e chamadas SIP

- Registo de utilizador autorizado.
- Tentativa de registo de utilizador externo.
- Deregisto de utilizador.
- Chamada entre utilizadores registados.
- Chamada para destinatário não registado.
- Terminação de chamada.

### Salas de conferência

- Entrada na sala comum.
- Abertura da sala de equipa pelo líder.
- Pedido de entrada com a sala fechada.
- Pedido de entrada com a sala aberta.
- Receção de SIP MESSAGE pelo líder.
- Aprovação através de `#`.
- Rejeição através de `*`.
- Encaminhamento de participante aprovado.
- Saída de participantes.

### Monitorização

- Contabilização de conferências efetuadas.
- Contabilização de tentativas falhadas.
- Deteção de indisponibilidade do servidor.
- Deteção de falhas de rede.
- Consulta das métricas através de gNMI.
- Validação do modelo YANG.
- Testes de armazenamento persistente e não persistente.

Os testes devem ser acompanhados de descrições dos cenários, resultados obtidos e capturas de tráfego SIP relevantes.

## 7. Documentação

A documentação do projeto deverá incluir:

- Modelo GRL.
- Requisitos funcionais.
- User Stories e Product Backlog.
- Diagramas de estados.
- Diagramas de sequência.
- Connection State Views nos cenários em que exista troca de média.
- Modelo de dados YANG.
- Descrição da arquitetura e dos componentes implementados.
- Procedimentos de configuração, execução e teste.

## 8. Instalação e execução

Esta secção deverá ser preenchida com os procedimentos efetivamente testados no ambiente do projeto.

Deverá incluir:

1. Pré-requisitos e versões necessárias.
2. Preparação do ambiente.
3. Configuração do Kamailio.
4. Configuração dos scripts Python/KEMI.
5. Configuração dos domínios e AoR.
6. Inicialização dos serviços.
7. Execução dos testes.
8. Consulta das métricas através de gNMI.

## 9. Equipa

| Elemento | Responsabilidade principal |
|---|---|
| Elemento 1 | Registo e gestão de utilizadores SIP |
| Elemento 2 | Validação do domínio e controlo de acesso |
| Elemento 3 | Gestão de chamadas e encaminhamento SIP |
| Elemento 4 | Monitorização, gNMI, YANG e documentação |

Todos os elementos participam na integração, validação e preparação da entrega final.

## 10. Estado do projeto

O estado de desenvolvimento, as tarefas concluídas e as funcionalidades em curso são acompanhados através do Trello e das Issues do GitHub.
