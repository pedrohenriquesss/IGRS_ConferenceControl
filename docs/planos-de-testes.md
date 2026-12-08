# Plano de Testes

## 1. Objetivo

Este documento define a estratégia de testes do projeto ConferenceControl, identificando as funcionalidades a validar, os procedimentos de teste e os resultados esperados.

O objetivo é verificar que o serviço funciona corretamente, cumpre os requisitos funcionais e não funcionais e permite a gestão de chamadas e conferências SIP.

## 2. Estratégia de Testes

Os testes serão realizados em várias etapas:

### 2.1. Testes unitários

Validam individualmente componentes e funções do sistema, nomeadamente:
- Validação do domínio dos utilizadores.
- Processamento de mensagens SIP.
- Gestão dos registos dos utilizadores.
- Gestão do estado das salas de conferência.
- Atualização das métricas.

### 2.2. Testes de integração

Verificam a comunicação entre os diferentes componentes:
- Kamailio e scripts Python KEMI.
- Utilizadores SIP e servidor.
- Componentes responsáveis pela gestão das conferências.
- Interface gNMI e sistema de métricas.
- Armazenamento das métricas.

### 2.3. Testes funcionais

Validam o comportamento do serviço do ponto de vista dos utilizadores, incluindo registo, chamadas, entrada e saída das salas e controlo de acesso.

### 2.4. Testes de monitorização

Verificam a recolha, disponibilização e armazenamento das métricas do serviço através de gNMI e do modelo YANG.

## 3. Ambiente de Testes

Os testes serão realizados num ambiente baseado em:
- Kamailio como servidor SIP.
- Python KEMI para implementação da lógica do serviço.
- Twinkle como cliente SIP.
- Docker para execução dos componentes.
- EdgeShark para observação e análise do tráfego SIP.
- gNMI para consulta das métricas.

A configuração concreta poderá ser ajustada durante a implementação.

## 4. Casos de Teste

### CT01 — Registo de utilizador SIP

**Requisito:** RF01

**Objetivo:** Verificar se um utilizador autorizado consegue registar-se no serviço.

**Passos:**
1. Iniciar o cliente SIP.
2. Configurar as credenciais de um utilizador pertencente ao domínio autorizado.
3. Enviar uma mensagem SIP REGISTER.
4. Verificar a resposta do servidor.

**Resultado esperado:**
- O servidor aceita o registo.
- É criada ou atualizada a associação entre o utilizador e o seu contacto SIP.
- O cliente recebe uma resposta de sucesso.

### CT02 — Deregisto de utilizador SIP

**Requisito:** RF02

**Objetivo:** Verificar se um utilizador consegue remover o seu registo.

**Passos:**
1. Registar um utilizador SIP.
2. Enviar uma mensagem REGISTER com expiração igual a zero.
3. Verificar a resposta do servidor.
4. Tentar contactar o utilizador após o deregisto.

**Resultado esperado:**
- O registo é removido.
- O servidor confirma o processamento do pedido.
- O utilizador deixa de estar disponível para receber chamadas através desse contacto.

### CT03 — Validação do domínio autorizado

**Requisito:** RF03

**Objetivo:** Garantir que apenas utilizadores pertencentes ao domínio autorizado podem utilizar o serviço.

**Passos:**
1. Enviar um pedido SIP REGISTER a partir de um utilizador do domínio autorizado.
2. Repetir o procedimento com um utilizador de um domínio diferente.
3. Comparar as respostas recebidas.

**Resultado esperado:**
- O utilizador autorizado consegue utilizar o serviço.
- O utilizador de um domínio não autorizado é rejeitado.

### CT04 — Estabelecimento de chamada SIP

**Requisito:** RF04

**Objetivo:** Verificar o estabelecimento de uma chamada entre dois utilizadores registados.

**Passos:**
1. Registar dois utilizadores SIP.
2. Iniciar uma chamada de um utilizador para o outro através de INVITE.
3. Atender a chamada no destinatário.
4. Verificar a troca de mensagens SIP durante o estabelecimento.

**Resultado esperado:**
- O servidor encaminha corretamente o pedido.
- A chamada é estabelecida.
- Os utilizadores conseguem iniciar uma sessão de comunicação.

### CT05 — Chamada para utilizador não registado

**Requisito:** RF06

**Objetivo:** Verificar o comportamento do serviço quando o destinatário não está registado.

**Passos:**
1. Registar um utilizador SIP.
2. Tentar estabelecer uma chamada para um utilizador que não está registado.
3. Observar a resposta SIP recebida.

**Resultado esperado:**
- A chamada não é estabelecida.
- O servidor devolve uma resposta SIP adequada à indisponibilidade do destinatário.

### CT06 — Terminação de chamada SIP

**Requisito:** RF05

**Objetivo:** Verificar se uma sessão pode ser terminada corretamente.

**Passos:**
1. Estabelecer uma chamada entre dois utilizadores.
2. Um dos utilizadores envia uma mensagem SIP BYE.
3. Verificar a resposta do servidor.
4. Confirmar que a sessão foi terminada.

**Resultado esperado:**
- O pedido BYE é processado.
- A sessão é terminada corretamente.
- Os recursos associados à chamada são libertados.

### CT07 — Entrada na sala comum

**Requisito:** RF07

**Objetivo:** Verificar se qualquer utilizador autorizado consegue entrar na sala comum.

**Passos:**
1. Registar um utilizador autorizado.
2. Iniciar uma chamada para a sala comum.
3. Verificar o encaminhamento do pedido.

**Resultado esperado:**
- O utilizador autorizado consegue entrar na sala comum.
- Não é necessária aprovação do líder.

### CT08 — Abertura e fecho da sala de equipa

**Requisito:** RF08

**Objetivo:** Verificar se o líder consegue controlar a disponibilidade da sala de equipa.

**Passos:**
1. Registar o líder.
2. O líder executa a operação de abertura da sala.
3. Verificar o estado da sala.
4. O líder executa a operação de fecho.
5. Verificar novamente o estado.

**Resultado esperado:**
- A sala passa ao estado aberto após a operação do líder.
- A sala passa ao estado fechado após a operação de fecho.
- O estado é mantido de forma consistente.

### CT09 — Pedido de entrada na sala de equipa

**Requisito:** RF09

**Objetivo:** Verificar se um utilizador pode solicitar entrada numa sala de equipa aberta.

**Passos:**
1. O líder abre a sala de equipa.
2. Outro utilizador autorizado solicita entrada.
3. Verificar o processamento do pedido.

**Resultado esperado:**
- O pedido de entrada é recebido pelo serviço.
- O pedido fica pendente de aprovação do líder.

### CT10 — Notificação do líder

**Requisito:** RF10

**Objetivo:** Verificar se o líder é notificado quando existe um pedido de entrada.

**Passos:**
1. Abrir a sala de equipa.
2. Um utilizador solicita entrada.
3. Verificar as mensagens recebidas pelo líder.

**Resultado esperado:**
- O líder recebe uma mensagem SIP MESSAGE.
- A mensagem identifica o utilizador que pretende entrar.

### CT11 — Aprovação e rejeição através de DTMF

**Requisito:** RF11

**Objetivo:** Verificar se o líder consegue aprovar ou rejeitar pedidos de entrada.

**Passos:**
1. Um utilizador solicita entrada na sala de equipa.
2. O líder recebe a notificação.
3. O líder envia o dígito DTMF `#`.
4. Repetir o procedimento com outro pedido, enviando `*`.

**Resultado esperado:**
- O dígito `#` aprova o pedido.
- O dígito `*` rejeita o pedido.
- O serviço executa a ação correspondente.

### CT12 — Encaminhamento de participante aprovado

**Requisito:** RF12

**Objetivo:** Verificar se um utilizador aprovado é encaminhado para a conferência.

**Passos:**
1. Abrir a sala de equipa.
2. Um utilizador solicita entrada.
3. O líder aprova o pedido através de DTMF.
4. Verificar o encaminhamento da chamada.

**Resultado esperado:**
- O utilizador aprovado é encaminhado para o servidor de conferência.
- O utilizador rejeitado não entra na conferência.

### CT13 — Saída da conferência

**Requisito:** RF13

**Objetivo:** Verificar a saída dos participantes e a regra de permanência do líder.

**Passos:**
1. Estabelecer uma conferência com o líder e pelo menos um participante.
2. Um participante abandona a conferência.
3. Verificar se a saída é processada corretamente.
4. Tentar terminar a participação do líder enquanto ainda existem outros participantes.

**Resultado esperado:**
- Os participantes conseguem abandonar a conferência.
- A saída é corretamente comunicada ao serviço.
- O líder é o último elemento a abandonar a sala de equipa.

### CT14 — Contabilização de conferências efetuadas

**Requisito:** RF14

**Objetivo:** Verificar se o serviço contabiliza as conferências realizadas com sucesso.

**Passos:**
1. Consultar o valor inicial da métrica.
2. Estabelecer uma conferência com sucesso.
3. Terminar a conferência.
4. Consultar novamente a métrica.

**Resultado esperado:**
- A métrica é incrementada após a realização de uma conferência bem-sucedida.

### CT15 — Contabilização de tentativas falhadas

**Requisito:** RF15

**Objetivo:** Verificar se o serviço contabiliza tentativas de conferência que falham devido à indisponibilidade do servidor ou a problemas de rede.

**Passos:**
1. Consultar o valor inicial da métrica.
2. Simular uma situação de indisponibilidade do servidor ou falha de rede.
3. Tentar iniciar uma conferência.
4. Consultar novamente a métrica.

**Resultado esperado:**
- A tentativa falhada é identificada.
- A métrica correspondente é incrementada.

### CT16 — Consulta de métricas através de gNMI

**Requisito:** RF16

**Objetivo:** Verificar se as métricas podem ser consultadas através da interface gNMI.

**Passos:**
1. Iniciar o componente responsável pela disponibilização das métricas.
2. Estabelecer uma ligação através de um cliente gNMI.
3. Consultar os valores definidos no modelo YANG.

**Resultado esperado:**
- A ligação gNMI é estabelecida.
- As métricas são disponibilizadas através dos caminhos definidos no modelo YANG.
- Os valores apresentados correspondem ao estado do serviço.

### CT17 — Armazenamento das métricas

**Requisito:** RF17

**Objetivo:** Verificar o comportamento do armazenamento persistente e não persistente das métricas.

**Passos:**
1. Gerar atividade que altere as métricas.
2. Consultar os valores armazenados.
3. Reiniciar o serviço.
4. Consultar novamente as métricas.

**Resultado esperado:**
- As métricas persistentes mantêm os seus valores após o reinício.
- As métricas não persistentes seguem o comportamento definido para esse tipo de armazenamento.

## 5. Registo dos Resultados

Cada caso de teste deverá ser executado e registado com um dos seguintes estados:

| Estado | Significado |
|---|---|
| Por executar | O teste ainda não foi realizado. |
| Aprovado | O resultado obtido corresponde ao esperado. |
| Reprovado | O resultado obtido não corresponde ao esperado. |
| Bloqueado | Não foi possível executar o teste devido a uma dependência ou impedimento. |

Os resultados deverão ser atualizados à medida que a implementação evolui.

## 6. Critérios de Aceitação Globais

Considera-se que o serviço cumpre os objetivos de teste quando:
- Os utilizadores autorizados conseguem registar-se e utilizar o serviço.
- Os pedidos SIP são corretamente processados e encaminhados.
- As salas de conferência respeitam as regras de acesso definidas.
- O líder consegue gerir os pedidos de entrada na sala de equipa.
- As métricas são atualizadas de acordo com a atividade do serviço.
- A interface gNMI permite consultar as métricas.
- O armazenamento das métricas respeita os requisitos de persistência.

## 7. Observações

- Os casos de teste devem ser atualizados se os requisitos ou a arquitetura sofrerem alterações.
- Os testes de integração devem ser realizados num ambiente funcional com os componentes necessários.
- Os resultados devem incluir evidências sempre que possível, como logs do Kamailio, mensagens SIP capturadas pelo EdgeShark e respostas do cliente gNMI.
- Os testes que dependem de funcionalidades ainda não implementadas devem permanecer como **Por executar**.