
# Sala de conferências de equipa

## Objetivo

Controlar o acesso à sala sip:team@acme.operator
através do líder sip:leadear@acme.operador.

## Diagrama de sequência — comportamento esperado

```mermaid
sequenceDiagram
    participant B as Bob
    participant K as Kamailio
    participant L as Lider
    participant F as Focus

    L->>K: INVITE team + SDP
    K->>F: INVITE + SDP
    F-->>K: 200 OK + SDP
    K-->>L: 200 OK + SDP
    L->>K: ACK
    K->>F: ACK
    L<<->>F: RTP

    B->>K: INVITE team + SDP
    K-->>B: 100 Trying
    K->>L: MESSAGE com AoR de Bob
    L-->>K: 200 OK

    alt Aprovacao
        L->>K: Decisao #
        K->>F: INVITE de Bob + SDP
        F-->>K: 200 OK + SDP
        K-->>B: 200 OK + SDP
        B->>K: ACK
        K->>F: ACK
        B<<->>F: RTP

        B->>K: BYE
        K->>F: BYE
        F-->>K: 200 OK
        K-->>B: 200 OK
    else Rejeicao
        L->>K: Decisao *
        K-->>B: Resposta SIP de recusa
        B->>K: ACK
    end

    L->>K: BYE
    K->>F: BYE
    F-->>K: 200 OK
    K-->>L: 200 OK
```

## Identificação dos diálogos

Identificadores simbólicos:

| Diálogo | Call-ID | From-tag | To-tag |
|---|---|---|---|
| Líder - Focus | C1 | L1 | F1 |
| Bob - Focus (se aprovado) | C2 | B1 | F2 |

O diálogo do líder inicia-se com a confirmação
do seu INVITE e termina com o respetivo BYE.

O diálogo de Bob apenas é confirmado quando
o pedido autorizado recebe uma resposta 2xx.

Em caso de rejeição não existe diálogo confirmado
nem troca de média de Bob com o Focus.

## Identificação das transações

| Transação | Branch simbólico | Intervalo de mensagens |
|---|---|---|
| INVITE líder - Kamailio | T1 | INVITE até resposta final |
| INVITE Kamailio - Focus (líder) | T2 | INVITE até resposta final |
| INVITE Bob - Kamailio | T3 | INVITE até resposta final |
| MESSAGE Kamailio - líder | T4 | MESSAGE até resposta final |
| INVITE Kamailio - Focus (Bob, se aprovado) | T5 | INVITE até resposta final |
| BYE Bob - Kamailio | T6 | BYE até resposta final |
| BYE Kamailio - Focus (Bob) | T7 | BYE até resposta final |
| BYE líder - Kamailio | T8 | BYE até resposta final |
| BYE Kamailio - Focus (líder) | T9 | BYE até resposta final |

O mecanismo concreto de transporte da decisão
do líder deverá ser identificado nas capturas.

## Critérios de aceitação

- O líder abre a sala de equipa.
- Uma sala fechada devolve uma resposta SIP
  de indisponibilidade temporária.
- O líder recebe o AoR do utilizador que pede entrada.
- A tecla # autoriza o acesso.
- A tecla * rejeita o acesso.
- Um utilizador rejeitado não estabelece sessão RTP.
- O líder é o último participante a sair.

## Estado da validação

Diagrama de especificação do comportamento esperado.
Os códigos SIP, identificadores, tempos e transporte
da decisão devem ser confirmados pelas capturas reais.
