# Sala de conferências de equipa — validação experimental

## Objetivo e evidência

Sala `sip:team@acme.operator`, líder `sip:leadear@acme.operador`. Capturas: [sala_equipa.pcapng](../../../tests/evidencias/sala_equipa.pcapng) e [sprint2_pin_and_team_closed.pcapng](../../../tests/evidencias/sprint2_pin_and_team_closed.pcapng). Log: [kamailio_sala_equipa.log](../../../tests/evidencias/kamailio_sala_equipa.log).

Líder (perfil do terminal Bob): `172.21.0.4:5090`; Alice: `172.21.0.3:5080`; Kamailio: `172.21.0.2:5060`, UDP. O participante que pede entrada é Alice, não Bob. Tempos relativos ao primeiro frame da respetiva captura. Os diagramas abaixo omitem tráfego de fundo e retransmissões, mas preservam os fluxos SIP relevantes.

## Sala fechada — captura sprint2_pin_and_team_closed

```mermaid
sequenceDiagram
    participant A as Alice
    participant K as Kamailio
    A->>K: F11 INVITE team + SDP
    K-->>A: F12 480 Team Room Not Available
    A->>K: F13 ACK
```

| Pedido → resposta (frames) | CSeq | Call-ID | From-tag | To-tag (resposta) | Via branch do pedido | Δt (ms) |
|---|---|---|---|---|---|---:|
| 11 → 12 | `330 INVITE` | `niwxkyoxtjxedcm@sipnet.alice` | `mpaax` | `9f76b4df6d025ad7fb366811020e1c0a.93a589a4` | `z9hG4bKdlowtrjy` | 24.207 |

ACK F13 usa o mesmo branch do INVITE (`z9hG4bKdlowtrjy`), por se tratar de resposta não-2xx; pedido → ACK: 0,025445 s. Não existe diálogo confirmado.

## Abertura e rejeição — captura sala_equipa

```mermaid
sequenceDiagram
    participant L as Líder
    participant K as Kamailio
    participant A as Alice
    L->>K: F19 INVITE team + SDP
    K-->>L: F20 200 Team Room Opened + SDP inactive
    L->>K: F23 ACK
    A->>K: F3708 INVITE team + SDP
    K-->>A: F3712 202 Access Request Sent To Leader + SDP inactive
    K->>L: F3720 MESSAGE com AoR de Alice
    A->>K: F3724 ACK
    L-->>K: F3795 200 OK
    Note over L,K: F9547 isComposing / F9549 400 Invalid Decision
    L->>K: F9979 MESSAGE *
    K-->>L: F9988 200 REJECTED
    K->>A: F9989 MESSAGE TEAM_ROOM_REJECTED
    A-->>K: F10015 200 OK
    A->>K: F12100 BYE
    K-->>A: F12101 200 Left Team Room
```

## Aprovação e encerramento — mesma captura

```mermaid
sequenceDiagram
    participant L as Líder
    participant K as Kamailio
    participant A as Alice
    A->>K: F12909 INVITE team + SDP
    K-->>A: F12910 202 Access Request Sent To Leader + SDP inactive
    K->>L: F12911 MESSAGE com AoR de Alice
    L-->>K: F12914 200 OK
    A->>K: F12916 ACK
    Note over L,K: F14203 isComposing / F14204 400 Invalid Decision
    L->>K: F14474 MESSAGE #
    K-->>L: F14476 200 APPROVED
    K->>A: F14477 MESSAGE TEAM_ROOM_APPROVED
    A-->>K: F14480 200 OK
    L->>K: F20430 BYE
    K-->>L: F20431 403 Leader Must Be Last To Leave
    A->>K: F23473 BYE
    K-->>A: F23474 200 Left Team Room
    L->>K: F23477 novo INVITE
    K-->>L: F23478 200 Leader Already In Team Room + SDP inactive
    L->>K: F23481 ACK
    L->>K: F23528 BYE
    K-->>L: F23530 200 Left Team Room
```

O 202 é resposta final 2xx ao INVITE, antes da decisão. O pedido fica pendente no estado aplicacional, não como transação INVITE SIP pendente. Aprovação/rejeição são MESSAGE independentes (não DTMF RTP nem uma segunda resposta final ao INVITE). A rejeição lógica não impede que exista diálogo SIP confirmado pelo 202. Não foi observado encaminhamento dos INVITE para Focus externo.

## Identificação das transações observadas

Δt = pedido até primeira resposta final capturada, em ms, por segmento SIP; retransmissões não constituem novas transações. As notificações UAC têm um segmento interno no loopback e um segmento encaminhado ao terminal, com branches distintos. O número de frame permite verificar cada valor no Wireshark.

| Pedido → resposta (frames) | CSeq | Call-ID | From-tag | To-tag (resposta) | Via branch do pedido | Δt (ms) |
|---|---|---|---|---|---|---:|
| 19 → 20 | `680 INVITE` | `nigduyngiptevwl@sipnet.bob` | `eksah` | `9f76b4df6d025ad7fb366811020e1c0a.7c3200a8` | `z9hG4bKcpnvtyjt` | 6.934 |
| 3708 → 3712 | `828 INVITE` | `ouktswkqsebhayc@sipnet.alice` | `wzani` | `9f76b4df6d025ad7fb366811020e1c0a.c7d121cc` | `z9hG4bKeifgkcxs` | 58.377 |
| 3719 → 3782 | `10 MESSAGE` | `6025129e29e7a369-9@172.21.0.2` | `55f81f7e17a7b1691160ca3ee4fca58d-14490496` | `rjykd` | `z9hG4bK4bc8.fce4dde5000000000000000000000000.0` | 637.385 |
| 3720 → 3795 | `10 MESSAGE` | `6025129e29e7a369-9@172.21.0.2` | `55f81f7e17a7b1691160ca3ee4fca58d-14490496` | `rjykd` | `z9hG4bK4bc8.e8fe102ccdf4b007cf97da7d11e23109.0; z9hG4bK4bc8.fce4dde5000000000000000000000000.0` | 629.411 |
| 9547 → 9549 | `82 MESSAGE` | `tuywqjzpydccxph@sipnet.bob` | `dqfyk` | `9f76b4df6d025ad7fb366811020e1c0a.5c35e964` | `z9hG4bKowuukoux` | 7.316 |
| 9979 → 9988 | `60 MESSAGE` | `cwzanizeifgkcxs@sipnet.bob` | `uktsw` | `9f76b4df6d025ad7fb366811020e1c0a.2772b4e3` | `z9hG4bKkqsebhay` | 37.417 |
| 9986 → 10014 | `10 MESSAGE` | `6025129e29e7a369-11@172.21.0.2` | `55f81f7e17a7b1691160ca3ee4fca58d-0839ece7` | `kclaa` | `z9hG4bK32f4.1a6ef367000000000000000000000000.0` | 228.365 |
| 9989 → 10015 | `10 MESSAGE` | `6025129e29e7a369-11@172.21.0.2` | `55f81f7e17a7b1691160ca3ee4fca58d-0839ece7` | `kclaa` | `z9hG4bK32f4.79235fc42bd8d00b69cb5925428180e6.0; z9hG4bK32f4.1a6ef367000000000000000000000000.0` | 226.641 |
| 12100 → 12101 | `829 BYE` | `ouktswkqsebhayc@sipnet.alice` | `wzani` | `9f76b4df6d025ad7fb366811020e1c0a.c7d121cc` | `z9hG4bKahapdefw` | 0.772 |
| 12909 → 12910 | `939 INVITE` | `ehmrrqerskntshu@sipnet.alice` | `guvyo` | `9f76b4df6d025ad7fb366811020e1c0a.1e87b820` | `z9hG4bKbxhqanxw` | 1.901 |
| 12904 → 12905 | `10 MESSAGE` | `6025129e29e7a36a-9@172.21.0.2` | `55f81f7e17a7b1691160ca3ee4fca58d-a9ee0496` | `esygh` | `z9hG4bK36c8.ea7d43b2000000000000000000000000.0` | 3.374 |
| 12911 → 12914 | `10 MESSAGE` | `6025129e29e7a36a-9@172.21.0.2` | `55f81f7e17a7b1691160ca3ee4fca58d-a9ee0496` | `esygh` | `z9hG4bK36c8.0aa281b211381d9014e292bed43a2b2c.0; z9hG4bK36c8.ea7d43b2000000000000000000000000.0` | 2.070 |
| 14203 → 14204 | `254 MESSAGE` | `aagwzgsammbsuja@sipnet.bob` | `tbprv` | `9f76b4df6d025ad7fb366811020e1c0a.b6c1d52d` | `z9hG4bKjiewmkcl` | 2.367 |
| 14474 → 14476 | `939 MESSAGE` | `qerskntshuguvyo@sipnet.bob` | `apdef` | `9f76b4df6d025ad7fb366811020e1c0a.0a6bd6a1` | `z9hG4bKwbqehmrr` | 15.530 |
| 14465 → 14466 | `10 MESSAGE` | `6025129e29e7a369-12@172.21.0.2` | `55f81f7e17a7b1691160ca3ee4fca58d-e641ece7` | `gcmaz` | `z9hG4bK2cb4.60b495d2000000000000000000000000.0` | 3.566 |
| 14477 → 14480 | `10 MESSAGE` | `6025129e29e7a369-12@172.21.0.2` | `55f81f7e17a7b1691160ca3ee4fca58d-e641ece7` | `gcmaz` | `z9hG4bK2cb4.5f3096a5c544cd2c208e17f6ca2983cf.0; z9hG4bK2cb4.60b495d2000000000000000000000000.0` | 2.419 |
| 20430 → 20431 | `681 BYE` | `nigduyngiptevwl@sipnet.bob` | `eksah` | `9f76b4df6d025ad7fb366811020e1c0a.7c3200a8` | `z9hG4bKgcmazmqg` | 0.678 |
| 23473 → 23474 | `940 BYE` | `ehmrrqerskntshu@sipnet.alice` | `guvyo` | `9f76b4df6d025ad7fb366811020e1c0a.1e87b820` | `z9hG4bKaeuljdcv` | 4.476 |
| 23477 → 23478 | `934 INVITE` | `pgqcfoqvroxpetr@sipnet.bob` | `lidjr` | `9f76b4df6d025ad7fb366811020e1c0a.0d95c3c5` | `z9hG4bKpvxrxkhd` | 15.676 |
| 23528 → 23530 | `935 BYE` | `pgqcfoqvroxpetr@sipnet.bob` | `lidjr` | `9f76b4df6d025ad7fb366811020e1c0a.0d95c3c5` | `z9hG4bKxdfmhaeu` | 15.170 |

F3756 e F3776 são retransmissões da primeira notificação UAC. Os timestamps de interfaces distintas podem não estar ordenados pelo número de frame; as durações são calculadas por segmento. ACK de 2xx fora da transação INVITE: F23 (`z9hG4bKjlomiobo`), F3724 (`z9hG4bKilcefyow`), F12916 (`z9hG4bKdwcwnuah`), F23481 (`z9hG4bKshnwndoi`). MESSAGE fora de diálogo não cria diálogo confirmado.

## Identificação e duração dos diálogos

| Diálogo SIP | Call-ID | From-tag | To-tag | Intervalo confirmado até BYE | Tempo (s) | Resultado BYE |
|---|---|---|---|---|---:|---|
| Líder inicial | `nigduyngiptevwl@sipnet.bob` | `eksah` | `9f76b4df6d025ad7fb366811020e1c0a.7c3200a8` | F20 → F20430 | 242.031923 | F20431 (403) |
| Alice (rejeição lógica) | `ouktswkqsebhayc@sipnet.alice` | `wzani` | `9f76b4df6d025ad7fb366811020e1c0a.c7d121cc` | F3712 → F12100 | 81.450735 | F12101 (200) |
| Alice (aprovação lógica) | `ehmrrqerskntshu@sipnet.alice` | `guvyo` | `9f76b4df6d025ad7fb366811020e1c0a.1e87b820` | F12910 → F23473 | 132.375157 | F23474 (200) |
| Líder (novo diálogo) | `pgqcfoqvroxpetr@sipnet.bob` | `lidjr` | `9f76b4df6d025ad7fb366811020e1c0a.0d95c3c5` | F23478 → F23528 | 0.842045 | F23530 (200) |

O intervalo indica o tempo observado entre resposta 2xx ao INVITE e envio de BYE; não constitui duração de áudio. O primeiro BYE do líder recebe 403 e a sala mantém o líder no estado aplicacional. O encerramento final ocorre através de novo Call-ID. Tempos adicionais:

- Espera da decisão de rejeição (INVITE F3708 → MESSAGE `*` F9979): 60,922632 s.
- Espera da decisão de aprovação (INVITE F12909 → MESSAGE `#` F14474): 15,137419 s.

## Resultado e limitações

A captura comprova controlo lógico de abertura, pedido, aprovação/rejeição, saída e proteção contra saída antecipada do líder. O mecanismo implementado difere do encaminhamento de INVITE pendente previsto no enunciado. O ficheiro de estado final regista sala fechada, sem líder, participantes ou pedidos pendentes. Não comprova mistura de áudio ou integração com um Focus externo. O log inclui erros de ensaios anteriores (por exemplo `_leave_team_room` ausente); não os confundir com os resultados da captura final. Ver [Connection State View](connection-state-view.md).
