
# Sala de conferências comum

## Objetivo

Permitir que os utilizadores autorizados do domínio
acme.operador acedam à sala sip:common@acme.operator.

## Diagrama de sequência — comportamento esperado

```mermaid
sequenceDiagram
    participant A as Alice
    participant K as Kamailio
    participant F as Focus

    A->>K: INVITE common + SDP
    K->>F: INVITE + SDP
    F-->>K: 200 OK + SDP
    K-->>A: 200 OK + SDP
    A->>K: ACK
    K->>F: ACK

    Note over A,F: Diálogo SIP estabelecido
    A<<->>F: RTP

    A->>K: BYE
    K->>F: BYE
    F-->>K: 200 OK
    K-->>A: 200 OK

    Note over A,F: Diálogo terminado
```

## Identificação das transações e diálogos

Identificadores simbólicos para especificação do cenário:

- Call-ID: C1
- From-tag: A1
- To-tag: F1
- Transação INVITE Alice/Kamailio: branch B1
- Transação INVITE Kamailio/Focus: branch B2
- Transação BYE Alice/Kamailio: branch B3
- Transação BYE Kamailio/Focus: branch B4

A transação INVITE decorre desde o pedido INVITE
até à resposta final, em cada segmento SIP.
O ACK de uma resposta 2xx é enviado separadamente.

O diálogo confirmado decorre desde a resposta 2xx
ao INVITE até à terminação da sessão por BYE.

A troca RTP decorre durante a sessão de média
estabelecida através da negociação SDP.

## Critérios de aceitação

- Utilizadores autorizados podem entrar na sala.
- O pedido é encaminhado para o servidor de conferências.
- A sessão de média é estabelecida.
- O pedido BYE termina a participação na conferência.
- Utilizadores não autorizados recebem uma resposta
  SIP de recusa.

## Estado da validação

Diagrama de especificação do comportamento esperado.
Os identificadores, tempos e fluxos efetivamente observados
devem ser confirmados através das capturas SIP/RTP.
