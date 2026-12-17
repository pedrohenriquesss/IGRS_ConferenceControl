# Requisitos — IGRS ConferenceControl 2.0

## 1. Introdução

Este documento identifica os requisitos funcionais e não funcionais do projeto **ConferenceControl 2.0**, desenvolvido no âmbito da unidade curricular de Integração de Redes e Gestão de Serviços (IGRS).

O sistema pretende disponibilizar serviços de comunicação baseados em SIP, incluindo o registo de utilizadores, o estabelecimento e terminação de chamadas e a gestão de salas de conferência. Inclui ainda mecanismos de monitorização e disponibilização de métricas.

Este documento constitui uma versão inicial da especificação. Os requisitos devem ser confirmados pela equipa com base no enunciado do projeto e atualizados sempre que forem tomadas decisões técnicas ou esclarecidos aspetos em aberto.

## 2. Atores do sistema

- **Utilizador SIP:** utilizador que utiliza um cliente SIP para se registar, realizar chamadas e participar em conferências.
- **Líder da sala de equipa:** utilizador responsável por abrir a sala de equipa e decidir sobre os pedidos de entrada nessa sala.
- **Servidor SIP (Kamailio):** componente responsável pelo processamento da sinalização SIP, gestão dos registos e encaminhamento dos pedidos.
- **Servidor de conferência/media:** componente responsável por fornecer os recursos necessários à conferência de áudio. O Kamailio trata a sinalização SIP, não devendo ser considerado, por si só, um misturador de áudio.
- **Sistema de monitorização:** componente que disponibiliza métricas do serviço através da interface gNMI, de acordo com o modelo YANG definido.
- **Administrador/operador:** responsável pela configuração, execução e acompanhamento do serviço, quando aplicável.

## 3. Requisitos funcionais

### 3.1. Registo e gestão de utilizadores

#### RF01 — Registo de utilizadores SIP

O sistema deve permitir que um utilizador SIP autorizado se registe através de uma mensagem `REGISTER`. Após a validação do pedido, o sistema deve guardar ou atualizar a associação entre o endereço SIP do utilizador e o respetivo contacto.

**Critérios de aceitação:**
- O servidor recebe e processa o pedido `REGISTER`.
- Um pedido válido de um utilizador autorizado é aceite.
- A associação entre o utilizador e o contacto fica guardada.
- O sistema envia uma resposta SIP adequada.
- Um novo registo atualiza a associação existente, quando aplicável.

#### RF02 — Deregisto de utilizadores SIP

O sistema deve permitir que um utilizador remova o seu registo através de uma mensagem `REGISTER` com expiração igual a zero.

**Critérios de aceitação:**
- O servidor recebe e processa o pedido de deregisto.
- O contacto correspondente é removido ou marcado como não registado na localização de registos.
- O sistema envia uma resposta SIP adequada.
- Um utilizador deregistado deixa de ser tratado como um destino atualmente registado.

#### RF03 — Validação do domínio autorizado

O sistema deve validar se os utilizadores e os pedidos SIP relevantes pertencem ao domínio autorizado definido para o serviço.

**Critérios de aceitação:**
- Os utilizadores pertencentes ao domínio autorizado podem utilizar o serviço, desde que cumpram as restantes condições.
- Os utilizadores de domínios não autorizados são rejeitados.
- A validação não se limita ao registo: é aplicada também às operações do serviço em que seja necessária.
- O sistema envia uma resposta SIP adequada em caso de rejeição.

> **Nota:** confirmar no enunciado o domínio e os endereços SIP exatos. A documentação de trabalho identifica `acme.operador` como domínio autorizado. Os endereços das salas devem ser transcritos exatamente como definidos na especificação.

### 3.2. Chamadas SIP

#### RF04 — Estabelecimento e encaminhamento de chamadas

O sistema deve permitir o estabelecimento de chamadas entre utilizadores SIP registados, encaminhando os pedidos `INVITE` para o contacto associado ao destinatário.

**Critérios de aceitação:**
- Um utilizador registado consegue iniciar uma chamada.
- O servidor consulta a informação de registo do destinatário.
- O pedido `INVITE` é encaminhado para o contacto correto.
- O destinatário recebe o pedido de chamada.
- As mensagens SIP necessárias ao estabelecimento da sessão são encaminhadas adequadamente.

#### RF05 — Terminação de chamadas

O sistema deve permitir terminar uma sessão SIP através de uma mensagem `BYE`, respeitando o diálogo estabelecido.

**Critérios de aceitação:**
- O servidor recebe e processa o pedido `BYE`.
- O pedido é encaminhado para o participante correspondente.
- A sessão é terminada corretamente.
- São processadas as respostas SIP adequadas.

#### RF06 — Tratamento de destinatários não registados

O sistema deve identificar chamadas destinadas a utilizadores sem contacto registado e evitar o encaminhamento para destinos inexistentes.

**Critérios de aceitação:**
- O servidor verifica se existe um contacto válido para o destinatário.
- Quando não existe registo, a chamada não é encaminhada para um contacto inexistente.
- O sistema devolve uma resposta SIP adequada à situação.

### 3.3. Gestão das salas de conferência

#### RF07 — Acesso à sala de conferência comum

O sistema deve permitir que qualquer utilizador autorizado entre na sala de conferência comum, sem necessidade de aprovação prévia do líder.

**Critérios de aceitação:**
- Um utilizador autorizado pode solicitar entrada na sala comum.
- O pedido é encaminhado para o serviço de conferência.
- Não é necessária aprovação do líder.
- Utilizadores não autorizados não podem utilizar a sala.

#### RF08 — Abertura e fecho da sala de equipa

O sistema deve permitir ao líder controlar a disponibilidade da sala de equipa, de acordo com as regras definidas no enunciado.

**Critérios de aceitação:**
- O líder consegue abrir a sala de equipa.
- O estado de disponibilidade da sala é atualizado.
- Quando a sala está fechada, os restantes utilizadores não entram diretamente.
- Quando a sala está aberta, os restantes utilizadores podem solicitar entrada.
- O estado da sala é mantido de forma consistente durante a utilização do serviço.

#### RF09 — Pedido de entrada na sala de equipa

O sistema deve permitir que um utilizador autorizado solicite entrada na sala de equipa quando esta se encontra aberta.

**Critérios de aceitação:**
- O sistema verifica se a sala está aberta.
- Um pedido feito com a sala fechada não é admitido como entrada normal.
- Um pedido feito com a sala aberta é encaminhado para o processo de aprovação.
- O utilizador recebe informação adequada sobre o estado do pedido.

#### RF10 — Notificação do líder

O sistema deve notificar o líder quando um utilizador solicita entrada na sala de equipa.

**Critérios de aceitação:**
- O pedido de entrada identifica o utilizador requerente.
- O líder recebe uma mensagem SIP `MESSAGE` com a identificação/endereço SIP do requerente.
- A notificação é enviada ao líder correto.
- O pedido fica associado ao processo de decisão correspondente.

#### RF11 — Aprovação ou rejeição através de DTMF

O sistema deve permitir que o líder aprove ou rejeite um pedido de entrada na sala de equipa através dos códigos DTMF definidos no projeto.

**Critérios de aceitação:**
- O sistema recebe os dígitos DTMF enviados pelo líder.
- O dígito `#` corresponde à aprovação do pedido.
- O dígito `*` corresponde à rejeição do pedido.
- Uma aprovação permite prosseguir com a entrada do participante.
- Uma rejeição impede a entrada do participante.
- O resultado é comunicado ou aplicado ao pedido correspondente.

#### RF12 — Encaminhamento de participantes aprovados

O sistema deve encaminhar para o servidor de conferência os participantes cuja entrada na sala de equipa tenha sido aprovada.

**Critérios de aceitação:**
- Apenas pedidos aprovados prosseguem para a conferência.
- O participante aprovado é encaminhado para o destino de conferência correto.
- Os participantes não aprovados não são adicionados à conferência.
- O estado do pedido é atualizado de forma consistente.

#### RF13 — Saída de participantes e encerramento da sala de equipa

O sistema deve permitir que os participantes abandonem a conferência e deve respeitar a regra de que o líder é o último elemento a sair da sala de equipa.

**Critérios de aceitação:**
- A saída de um participante é processada corretamente.
- A sinalização de terminação é encaminhada para o componente de conferência, quando aplicável.
- O estado da sala é atualizado quando um participante sai.
- A sala de equipa não é considerada encerrada enquanto o líder ainda estiver presente.
- Quando o líder abandona a sala e já não existem participantes, a sala pode ser considerada encerrada, de acordo com as regras do serviço.

### 3.4. Monitorização e métricas

#### RF14 — Contabilização de conferências efetuadas

O sistema deve contabilizar o número total de conferências realizadas com sucesso.

**Critérios de aceitação:**
- Uma conferência concluída com sucesso é contabilizada.
- A métrica é atualizada de acordo com o evento definido pela equipa (por exemplo, conclusão da conferência).
- A métrica pode ser consultada pelo mecanismo de monitorização.

#### RF15 — Contabilização de tentativas de conferência falhadas

O sistema deve contabilizar as tentativas de conferência que falham devido à indisponibilidade do servidor de conferência ou a falhas de rede, conforme definido no projeto.

**Critérios de aceitação:**
- As falhas abrangidas pela especificação são identificadas.
- Cada tentativa falhada relevante é contabilizada de acordo com a regra definida.
- A métrica é atualizada e disponibilizada para consulta.
- O sistema distingue, sempre que possível, falhas de conferência de conferências concluídas com sucesso.

#### RF16 — Disponibilização de métricas através de gNMI

O sistema deve disponibilizar as métricas de monitorização através de uma interface gNMI, utilizando o modelo de dados YANG definido para o projeto.

**Critérios de aceitação:**
- Existe um modelo YANG que descreve as métricas disponibilizadas.
- A interface gNMI permite consultar as métricas definidas.
- Os valores devolvidos correspondem aos valores registados pelo sistema.
- A estrutura e os nomes dos dados são consistentes com o modelo YANG.

#### RF17 — Armazenamento persistente e não persistente de métricas

O sistema deve suportar o armazenamento das métricas de acordo com os requisitos de persistência definidos para o projeto.

**Critérios de aceitação:**
- As métricas identificadas como persistentes mantêm-se após reinício do componente responsável pelo seu armazenamento.
- As métricas identificadas como não persistentes podem ser reinicializadas quando o serviço é reiniciado.
- O comportamento de cada métrica está documentado.
- As métricas armazenadas podem ser disponibilizadas através do mecanismo de monitorização, quando aplicável.

## 4. Requisitos não funcionais

#### RNF01 — Interoperabilidade SIP

O sistema deve utilizar sinalização SIP de acordo com os procedimentos e mensagens aplicáveis, permitindo a comunicação com clientes SIP compatíveis.

#### RNF02 — Modularidade

A solução deve separar, sempre que adequado, a lógica de registo, encaminhamento de chamadas, gestão de conferências e monitorização, facilitando a manutenção e os testes.

#### RNF03 — Fiabilidade

O sistema deve tratar erros de processamento, destinos não registados e indisponibilidade de componentes sem deixar estados de chamadas ou pedidos de entrada inconsistentes.

#### RNF04 — Segurança e controlo de acesso

O sistema deve impedir que utilizadores de domínios não autorizados acedam às funcionalidades reservadas aos utilizadores autorizados.

#### RNF05 — Consistência dos estados

O estado dos registos SIP, das salas de conferência e dos pedidos de entrada deve ser atualizado de forma consistente perante operações concorrentes e falhas.

#### RNF06 — Monitorização

As métricas definidas para o serviço devem ser disponibilizadas de forma estruturada e coerente com o modelo YANG e a interface gNMI.

#### RNF07 — Manutenibilidade

O código e a documentação devem estar organizados de forma a permitir a compreensão, correção e evolução dos componentes do sistema.

#### RNF08 — Testabilidade

As funcionalidades devem ser desenvolvidas de modo a permitir testes isolados e testes de integração, com resultados verificáveis.

#### RNF09 — Reprodutibilidade do ambiente

A configuração do ambiente de desenvolvimento e execução deve estar documentada, permitindo que os elementos da equipa reproduzam os procedimentos necessários.

## 5. Regras de negócio

- **RN01 — Domínio autorizado:** apenas utilizadores pertencentes ao domínio autorizado podem utilizar as funcionalidades protegidas do serviço.
- **RN02 — Sala comum:** a entrada de utilizadores autorizados na sala comum não depende da aprovação do líder.
- **RN03 — Sala de equipa:** a entrada de outros utilizadores depende de a sala estar aberta e da aprovação do líder.
- **RN04 — Decisão do líder:** `#` aprova e `*` rejeita o pedido de entrada, conforme definido no projeto.
- **RN05 — Última saída:** o líder é o último participante a abandonar a sala de equipa.
- **RN06 — Métricas:** as conferências concluídas e as tentativas falhadas são contabilizadas segundo as definições acordadas pela equipa.

## 6. Matriz de rastreabilidade inicial

A tabela seguinte relaciona os requisitos com as áreas de trabalho. Os identificadores das Issues devem ser confirmados e atualizados no GitHub à medida que o backlog for consolidado.

| Requisito | Área | Issue/atividade relacionada |
|---|---|---|
| RF01 | Registo SIP | REGISTER |
| RF02 | Deregisto SIP | DEREGISTER |
| RF03 | Validação de domínio | Segurança/validação |
| RF04 | Encaminhamento de chamadas | INVITE |
| RF05 | Terminação de chamadas | BYE |
| RF06 | Destinatário não registado | Tratamento de erro |
| RF07 | Sala comum | Gestão de conferências |
| RF08 | Abertura/fecho da sala de equipa | Gestão de estado da sala |
| RF09 | Pedido de entrada | Gestão de acesso |
| RF10 | Notificação do líder | SIP MESSAGE |
| RF11 | Aprovação/rejeição | DTMF |
| RF12 | Encaminhamento de participante | Servidor de conferência |
| RF13 | Saída de participantes | BYE/estado da sala |
| RF14 | Conferências efetuadas | Métricas |
| RF15 | Tentativas falhadas | Métricas |
| RF16 | Interface de monitorização | gNMI/YANG |
| RF17 | Persistência de métricas | Armazenamento |