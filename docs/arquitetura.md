# Arquitetura do Sistema — ConferenceControl

## 1. Introdução

O ConferenceControl é um serviço de comunicação baseado no protocolo SIP (Session Initiation Protocol), desenvolvido com o objetivo de permitir o registo de utilizadores, o estabelecimento e a terminação de chamadas de voz e a gestão de salas de conferência.

O sistema utiliza o Kamailio como servidor SIP e Python KEMI para implementar a lógica de controlo do serviço. A arquitetura contempla ainda componentes de suporte à gestão das conferências, monitorização e armazenamento de métricas.

Este documento apresenta os principais componentes do sistema, as suas responsabilidades e a forma como comunicam entre si.

## 2. Visão Geral da Arquitetura

A arquitetura segue uma abordagem modular, na qual cada componente desempenha responsabilidades específicas.

Os principais componentes são:

1. **Clientes SIP:** representam os utilizadores que acedem ao serviço.
2. **Servidor SIP (Kamailio):** recebe e encaminha as mensagens SIP.
3. **Lógica de serviço (Python KEMI):** implementa as regras de negócio e o processamento dos pedidos.
4. **Gestão de registos:** mantém a informação relativa aos utilizadores registados e aos respetivos contactos SIP.
5. **Gestão de conferências:** controla o acesso às salas comum e de equipa.
6. **Servidor de conferência:** disponibiliza os recursos necessários à comunicação de vários participantes.
7. **Sistema de monitorização:** recolhe e disponibiliza métricas através de gNMI.
8. **Armazenamento de métricas:** permite guardar os dados de monitorização de forma persistente ou não persistente.

## 3. Componentes do Sistema

### 3.1. Clientes SIP

Os clientes SIP representam os utilizadores do serviço e comunicam com o servidor através de mensagens SIP.

No ambiente de desenvolvimento, é utilizado o Twinkle como cliente SIP.

As principais responsabilidades são:
- Efetuar o registo no serviço através de REGISTER.
- Cancelar o registo através de REGISTER com expiração igual a zero.
- Iniciar chamadas através de INVITE.
- Terminar chamadas através de BYE.
- Receber notificações através de SIP MESSAGE.
- Enviar informação DTMF para aprovação ou rejeição de pedidos de entrada nas salas de equipa.

Os utilizadores devem pertencer ao domínio autorizado para poderem utilizar o serviço.

### 3.2. Servidor SIP — Kamailio

O Kamailio constitui o componente central da arquitetura, sendo responsável pelo processamento e encaminhamento das mensagens SIP.

As suas principais responsabilidades são:
- Receber mensagens SIP dos clientes.
- Encaminhar os pedidos para a lógica de serviço implementada em Python KEMI.
- Processar os pedidos de registo e deregisto.
- Encaminhar chamadas entre utilizadores.
- Gerir o encaminhamento de mensagens SIP.
- Processar os pedidos de terminação de chamadas.
- Comunicar com os restantes componentes necessários ao funcionamento do serviço.

O Kamailio é responsável pela sinalização SIP, não realizando, por si só, a mistura de áudio dos participantes numa conferência.

### 3.3. Lógica de Serviço — Python KEMI

A lógica de negócio é implementada através de scripts Python integrados no Kamailio utilizando a interface KEMI.

Este componente permite separar as regras específicas do ConferenceControl do processamento geral das mensagens SIP.

As suas responsabilidades incluem:

- Validar o domínio dos utilizadores.
- Processar os pedidos de registo e deregisto.
- Consultar e atualizar os registos dos utilizadores.
- Gerir o estabelecimento e a terminação de chamadas.
- Verificar a disponibilidade dos destinatários.
- Controlar o estado das salas de conferência.
- Processar pedidos de entrada nas salas.
- Gerir a aprovação e rejeição de participantes.
- Atualizar as métricas associadas ao funcionamento do serviço.

A lógica de serviço comunica com os restantes componentes através das interfaces disponibilizadas pelo Kamailio e pelos mecanismos de integração definidos na implementação.

### 3.4. Gestão de Registos

A gestão de registos é responsável por manter a informação dos utilizadores que se encontram registados no serviço.

Esta informação permite identificar os contactos SIP associados a cada utilizador e determinar para onde devem ser encaminhadas as chamadas.

As principais operações são:

- Criar ou atualizar um registo após um pedido REGISTER válido.
- Remover um registo após um pedido de deregisto.
- Consultar a informação de um destinatário durante o estabelecimento de uma chamada.
- Identificar utilizadores que não se encontram registados.

O modelo GRL identifica o armazenamento dos registos numa base de dados como uma das tarefas necessárias ao funcionamento do serviço.

A tecnologia concreta de armazenamento deverá ser definida de acordo com a implementação.

### 3.5. Gestão de Conferências

A gestão de conferências é responsável por controlar o acesso dos utilizadores às salas disponíveis.

São consideradas duas salas:

**Sala comum**
- Qualquer utilizador autorizado pode solicitar entrada.
- Não é necessária aprovação do líder.
- Os pedidos são encaminhados para o servidor de conferência.

**Sala de equipa**
- A sala é controlada pelo líder.
- O líder pode abrir ou fechar a sala.
- Quando a sala está fechada, os restantes utilizadores não podem entrar.
- Quando está aberta, os utilizadores podem solicitar entrada.
- O líder recebe uma notificação SIP MESSAGE com a identificação do utilizador que pretende entrar.
- O líder pode aprovar o pedido através do dígito DTMF `#` ou rejeitá-lo através de `*`.
- Os participantes aprovados são encaminhados para a conferência.
- O líder deve ser o último elemento a abandonar a sala.

Este componente mantém o estado da sala e os pedidos de entrada, garantindo que as regras de acesso são respeitadas.

### 3.6. Servidor de Conferência

O servidor de conferência é responsável por disponibilizar os recursos necessários à comunicação entre vários participantes.

O Kamailio trata da sinalização e do encaminhamento SIP, enquanto o servidor de conferência assegura as funcionalidades de comunicação em grupo que não são realizadas pelo Kamailio.

As suas responsabilidades incluem:
- Receber os participantes encaminhados para uma conferência.
- Permitir a comunicação entre vários participantes.
- Gerir a entrada e saída dos participantes.
- Terminar a sessão de conferência quando aplicável.

A tecnologia e o mecanismo concreto de integração com este componente deverão ser definidos e documentados durante a implementação.

### 3.7. Sistema de Monitorização

O sistema de monitorização permite acompanhar o funcionamento do serviço através de métricas.

São consideradas duas métricas principais:

- **Conferências efetuadas:** número de conferências realizadas com sucesso.
- **Tentativas de conferência falhadas:** número de tentativas que falharam devido à indisponibilidade do servidor ou a problemas de rede.

As métricas são atualizadas pela lógica do serviço de acordo com os acontecimentos relevantes.

A sua disponibilização é realizada através de uma interface gNMI, utilizando um modelo YANG para definir a estrutura e os caminhos de consulta dos dados.

### 3.8. Armazenamento de Métricas

O armazenamento de métricas permite manter os dados recolhidos pelo sistema de monitorização.

São considerados dois tipos de armazenamento:

- **Persistente:** os valores são mantidos mesmo após o reinício do serviço.
- **Não persistente:** os valores existem apenas durante o período de execução definido para este tipo de armazenamento.

O mecanismo de armazenamento deverá assegurar que os valores disponibilizados através de gNMI correspondem aos dados efetivamente recolhidos pelo serviço.

## 4. Comunicação entre Componentes

A comunicação entre os componentes é realizada através de diferentes mecanismos, de acordo com a sua finalidade.

| Origem | Destino | Mecanismo | Finalidade |
|---|---|---|---|
| Cliente SIP | Kamailio | SIP | Envio de REGISTER, INVITE, BYE e outros pedidos |
| Kamailio | Python KEMI | Integração KEMI | Execução da lógica de serviço |
| Python KEMI | Gestão de registos | Acesso aos dados | Consultar e atualizar contactos SIP |
| Python KEMI | Gestão de conferências | Lógica interna | Controlar salas e pedidos de entrada |
| Kamailio / lógica de serviço | Servidor de conferência | Integração SIP | Encaminhar participantes e sessões |
| Sistema de monitorização | Armazenamento de métricas | Acesso aos dados | Guardar e consultar métricas |
| Cliente gNMI | Sistema de monitorização | gNMI | Consultar métricas |

A comunicação entre os clientes e o Kamailio utiliza o protocolo SIP. Os restantes mecanismos dependem das interfaces e tecnologias adotadas na implementação.

## 5. Fluxos Principais de Funcionamento

### 5.1. Registo de Utilizador

1. O utilizador envia um pedido SIP REGISTER.
2. O Kamailio recebe o pedido.
3. A lógica Python KEMI verifica se o domínio do utilizador é autorizado.
4. Se o domínio for válido, o pedido de registo é processado.
5. A informação do utilizador e do respetivo contacto é guardada ou atualizada.
6. O servidor devolve uma resposta SIP ao cliente.

Caso o domínio não seja autorizado, o pedido é rejeitado.

### 5.2. Estabelecimento de Chamada

1. O utilizador de origem envia um pedido SIP INVITE.
2. O Kamailio recebe e encaminha o pedido para a lógica de serviço.
3. É verificado o domínio e o estado do destinatário.
4. Se o destinatário estiver registado, o INVITE é encaminhado para o respetivo contacto.
5. O destinatário recebe o pedido e pode aceitar a chamada.
6. A sessão é estabelecida.

Se o destinatário não estiver registado, o serviço devolve uma resposta SIP adequada.

### 5.3. Terminação de Chamada

1. Um dos participantes envia um pedido SIP BYE.
2. O Kamailio recebe e processa o pedido.
3. A lógica de serviço trata da terminação da sessão.
4. São libertados os recursos associados à chamada.
5. É devolvida a resposta SIP correspondente.

### 5.4. Entrada na Sala de Equipa

1. O líder abre a sala de equipa.
2. Um utilizador autorizado solicita entrada.
3. O serviço verifica o estado da sala.
4. É enviado um SIP MESSAGE ao líder com a identificação do requerente.
5. O líder decide se aprova ou rejeita o pedido através de DTMF.
6. Se o pedido for aprovado, o participante é encaminhado para o servidor de conferência.
7. Se for rejeitado, o participante não entra na sala.

### 5.5. Monitorização

1. O serviço regista os acontecimentos relevantes para as métricas.
2. Os valores são atualizados.
3. Os dados são disponibilizados através da interface gNMI.
4. Um cliente gNMI consulta as métricas utilizando os caminhos definidos no modelo YANG.
5. Os valores são mantidos de acordo com as regras de armazenamento persistente e não persistente.

## 6. Requisitos Não Funcionais e Qualidade

A arquitetura deverá considerar os seguintes aspetos:

### Segurança
- Apenas utilizadores do domínio autorizado podem utilizar o serviço.
- Os pedidos devem ser validados antes de serem processados.
- A informação sensível não deve ser exposta indevidamente.

### Fiabilidade
- As mensagens SIP devem ser processadas e encaminhadas corretamente.
- Os registos dos utilizadores devem manter informação consistente.
- As falhas de comunicação devem ser identificadas sempre que possível.

### Disponibilidade
- Os componentes necessários ao funcionamento do serviço devem estar disponíveis.
- A indisponibilidade do servidor de conferência deve ser considerada na contabilização de tentativas falhadas.

### Modularidade
- A lógica de negócio deve estar separada das responsabilidades de sinalização SIP.
- Os componentes devem possuir responsabilidades bem definidas.
- A arquitetura deve facilitar a manutenção e evolução do serviço.

### Monitorização
- As métricas devem refletir o funcionamento real do serviço.
- A interface gNMI deve disponibilizar os dados de acordo com o modelo YANG.

## 7. Ambiente de Execução

O ambiente de desenvolvimento e execução utiliza Docker para organizar e executar os diferentes componentes.

As principais tecnologias e ferramentas consideradas são:

| Tecnologia | Utilização |
|---|---|
| Kamailio | Servidor e encaminhamento SIP |
| Python | Implementação da lógica de serviço |
| Python KEMI | Integração dos scripts Python com Kamailio |
| Twinkle | Cliente SIP para testes |
| Docker | Execução e isolamento dos componentes |
| EdgeShark | Captura e análise de tráfego SIP |
| gNMI | Consulta de métricas |
| YANG | Definição da estrutura das métricas |
| JUCMnav | Modelação dos objetivos e requisitos através de GRL |

A configuração concreta dos serviços e respetivos contentores encontra-se nos ficheiros de configuração do ambiente Docker.

## 8. Relação com o Modelo GRL

O modelo GRL desenvolvido no JUCMnav representa os principais objetivos do sistema e as responsabilidades dos seus atores.

São identificados dois atores:

- Utilizador SIP.
- Servidor SIP (Kamailio).

Do lado do utilizador, o objetivo principal é comunicar através do serviço SIP, decomposto nos seguintes objetivos:
- Registar-se no serviço SIP.
- Cancelar o registo SIP.
- Estabelecer chamada de voz.
- Terminar chamada de voz.

Do lado do servidor, o objetivo principal é prestar serviços de comunicação SIP, decomposto em:
- Gerir registos de utilizadores.
- Validar domínio dos utilizadores.
- Gerir estabelecimento de chamadas.
- Gerir terminação de chamadas.

O modelo detalha ainda as tarefas necessárias para concretizar estes objetivos, nomeadamente o processamento de REGISTER, INVITE e BYE, a consulta do estado do destinatário e a libertação de recursos.

São também representados objetivos de qualidade relacionados com:
- Segurança do serviço.
- Fiabilidade das comunicações.
- Disponibilidade do serviço.

O modelo GRL constitui, assim, uma representação dos objetivos e das dependências entre o utilizador e o servidor SIP.

A gestão de conferências e a monitorização são também abrangidas pela arquitetura e pelos requisitos do projeto, embora ainda não estejam explicitamente representadas no modelo GRL fornecido.

## 9. Considerações Finais

A arquitetura do ConferenceControl organiza o serviço em componentes com responsabilidades distintas, permitindo separar a sinalização SIP, a lógica de negócio, a gestão de conferências e a monitorização.

A utilização do Kamailio em conjunto com Python KEMI permite implementar as funcionalidades de comunicação e controlo do serviço, enquanto os componentes de conferência e monitorização complementam a solução.

Esta organização procura garantir modularidade, fiabilidade, segurança e facilidade de evolução, mantendo uma correspondência entre os requisitos definidos, o modelo GRL e a implementação do sistema.