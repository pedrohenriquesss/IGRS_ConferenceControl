# ConferenceControl 2.0 - Grupo 3

Trabalho prático da unidade curricular de **Inteligência e Gestão de Redes e Serviços (IGRS)** - 2026/2027.

## 1. Descrição do projeto

O ConferenceControl 2.0 consiste no desenvolvimento de um serviço suplementar de telecomunicações baseado em SIP, que permite gerir o registo de utilizadores, estabelecer sessões de voz, controlar o acesso a salas de conferência e monitorizar o funcionamento do serviço.

A implementação utiliza Kamailio com scripts Python através da interface KEMI, complementada por mecanismos de monitorização baseados em gNMI e modelos de dados definidos em YANG.

## 2. Funcionalidades

### 2.1. Gestão de utilizadores SIP

- Registo de utilizadores através de `REGISTER`.
- Deregisto de utilizadores.
- Atualização da base de dados de registos.
- Validação do domínio autorizado `acme.operador` (e suporte alternativo à validação via PIN `0000` enviado para `sip:validar@acme.operador`).
- Rejeição de utilizadores pertencentes a domínios não autorizados.

### 2.2. Gestão de chamadas

- Estabelecimento de sessões de voz através de `INVITE`.
- Consulta do estado de registo do destinatário.
- Encaminhamento de chamadas para utilizadores registados.
- Tratamento de chamadas destinadas a utilizadores não registados.
- Terminação de sessões através de `BYE`.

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
- Notificação do líder através de `SIP MESSAGE`.
- Inclusão do AoR do requerente na notificação.
- Aprovação de pedidos através da tecla `#`.
- Rejeição de pedidos através da tecla `*`.
- Encaminhamento dos participantes aprovados para o servidor de conferências.
- Encaminhamento dos pedidos de fim de sessão para o servidor.

Considera-se que o líder é o último participante a abandonar a sala de equipa.

### 2.4. Monitorização

O serviço disponibiliza os seguintes indicadores (KPIs):

1. Número total de conferências efetuadas (`completed-conferences`).
2. Número de tentativas de conferência falhadas por indisponibilidade do servidor ou falha da rede (`failed-conference-attempts`).

As métricas são:

- Armazenadas de forma persistente (`data/metrics.json`) e não persistente (em memória).
- Disponíveis através de gNMI (`src/gnmi_server.py`).
- Definidas formalmente em YANG (`yang/conference-control.yang`).

## 3. Tecnologias utilizadas

- **SIP** — sinalização e gestão de sessões.
- **Kamailio** — servidor SIP.
- **Python KEMI** — implementação da lógica do serviço.
- **gNMI** — acesso às métricas de monitorização.
- **YANG** — definição da estrutura dos dados de monitorização.
- **Docker** — preparação e execução do ambiente de desenvolvimento e testes.

## 4. Estrutura do repositório

A organização efetiva do projeto é:

    IGRS_ConferenceControl/
    ├── ambiente/
    │   └── Configuração do ambiente e serviços (Kamailio, Twinkle, EdgeShark)
    ├── data/
    │   └── Armazenamento persistente das métricas (metrics.json)
    ├── docs/
    │   └── Documentação, diagramas e GRL
    ├── src/
    │   ├── conference_control.py
    │   ├── storage.py
    │   ├── metrics.py
    │   └── gnmi_server.py
    ├── tests/
    │   └── evidencias/
    ├── yang/
    │   └── conference-control.yang
    ├── README.md
    ├── .gitattributes
    └── .gitignore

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

A validação do serviço contempla os seguintes cenários:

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
- Receção de `SIP MESSAGE` pelo líder.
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

Os testes são acompanhados de descrições dos cenários, resultados obtidos e capturas de tráfego SIP relevantes (`tests/evidencias/`).

## 7. Documentação

A documentação do projeto inclui:

- Modelo GRL (`docs/requisitos.md`).
- Requisitos funcionais (`docs/requisitos.md`).
- User Stories e Product Backlog (`docs/sprint-planning.md`).
- Diagramas de estados (`docs/diagramas/`).
- Diagramas de sequência (`docs/diagramas/`).
- Connection State Views nos cenários em que exista troca de média (`docs/diagramas/`).
- Modelo de dados YANG (`yang/conference-control.yang`).
- Descrição da arquitetura e dos componentes implementados (`docs/arquitetura.md`).
- Procedimentos de configuração, execução e teste (`docs/planos-de-testes.md`).

## 8. Instalação e execução

### 8.1. Pré-requisitos e versões necessárias

- **Docker** e **Docker Compose** (v2+) para execução do servidor Kamailio, terminais Twinkle e EdgeShark.
- **Python 3.10+** com `pip` para execução do servidor/cliente gNMI e validação do modelo YANG (`pyang`).
- **Git** para controlo de versões.

### 8.2. Preparação do ambiente

Clonar o repositório e instalar as dependências Python (em Windows PowerShell):

    git clone https://github.com/pedrohenriquesss/IGRS_ConferenceControl.git
    cd IGRS_ConferenceControl
    New-Item -ItemType Directory -Force -Path data
    pip install -r requirements.txt

### 8.3. Configuração do Kamailio e dos scripts Python/KEMI

- A configuração do Kamailio encontra-se em `ambiente/app.cfg` (e `ambiente/scripts/app.cfg`), carregando o módulo `app_python3` e delegando o processamento SIP para `src/conference_control.py`.
- A lógica SIP, gestão das salas e contabilização de KPIs está implementada em `src/conference_control.py`.

### 8.4. Configuração dos domínios e AoR

- **Domínio dos utilizadores SIP:** `acme.operador` (configurável via variável de ambiente `SIP_DOMAIN`).
- **Domínio das salas de conferência:** `acme.operator`.
- **Sala Comum:** `sip:common@acme.operator`
- **Sala de Equipa:** `sip:team@acme.operator`
- **Líder da Sala de Equipa:** `sip:leadear@acme.operador`
- **Validação alternativa por PIN:** `sip:validar@acme.operador` (PIN `0000`).

### 8.5. Inicialização dos serviços

1. **Arrancar o ambiente SIP (Kamailio + Twinkle):**

    docker compose -f ambiente/compose-proxy-tm.yaml up -d
    docker compose -f ambiente/compose-proxy-tm.yaml logs -f kamailio_a

2. **Sincronizar o estado do Kamailio e arrancar o servidor gNMI (noutro terminal PowerShell):**

    docker cp kamailio_a:/tmp/conference_control_rooms.json data/conference_control_rooms.json
    $env:KAMAILIO_STATE_FILE = "data/conference_control_rooms.json"
    python src/gnmi_server.py --port 57400

   Para observar a atualização dos KPIs durante os testes:
   - Efetuar uma consulta inicial (`--client`) para estabelecer a referência atual das métricas persistentes (`data/metrics.json`).
   - Realizar a conferência SIP no ambiente Docker.
   - Repetir o comando `docker cp` para atualizar a cópia local do estado e executar nova consulta gNMI.

> **Nota arquitetural (Focus / RTP):** O Kamailio (Python KEMI) implementa o plano de controlo SIP (registo, validação de domínio/PIN, gestão do estado das salas e decisão `#`/`*`). A mistura de média RTP e o servidor de conferências (*Focus*) encontram-se modelados nos diagramas de sequência e *Connection State View*, prontos para encaminhamento para um servidor de média dedicado.


### 8.6. Execução dos testes

1. **Validar sintaxe dos ficheiros Python e o modelo YANG:**

    python -m py_compile src/conference_control.py src/storage.py src/metrics.py src/gnmi_server.py
    pyang yang/conference-control.yang

   *(Nota: Em ambientes Windows com Python 3.14+, caso o `pyang` apresente erro de `pkgutil.find_loader`, validar através de:)*

    python -c "import sys, pkgutil, importlib.util; pkgutil.find_loader = importlib.util.find_spec; sys.argv = ['pyang', '-f', 'tree', 'yang/conference-control.yang']; from pyang.scripts.pyang_tool import run; run()"

2. **Testar cenários SIP no ambiente Docker (Kamailio + Twinkle + EdgeShark/Wireshark):**
   - Registar os utilizadores `alice@acme.operador`, `bob@acme.operador` e `leadear@acme.operador` nos terminais Twinkle.
   - Testar chamadas ponto-a-ponto, entrada na sala comum (`sip:common@acme.operator`) e fluxo completo da sala de equipa (`sip:team@acme.operator` com `#` e `*`).
   - Guardar as capturas de tráfego `.pcapng` na pasta `tests/evidencias/`.

### 8.7. Consulta das métricas através de gNMI

Com o servidor gNMI ativo (`python src/gnmi_server.py --port 57400`), consultar os KPIs:

    python src/gnmi_server.py --client --port 57400 --path /conference-control/metrics
    python src/gnmi_server.py --client --port 57400 --path /conference-control/metrics/persistent
    python src/gnmi_server.py --client --port 57400 --path /conference-control/metrics/non-persistent
    python src/gnmi_server.py --client --port 57400 --path /conference-control/rooms

## 9. Equipa

| Nome | Número |
|---|---|
| Pedro Henriques | 122651 |
| Eduardo Sousa | 122606 |
| Eduardo Real | 122608 |
| André Apostol | 122629 |
