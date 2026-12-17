# Sala de conferências comum — validação experimental

## Objetivo e evidência

Acesso autorizado a `sip:common@acme.operator`. Evidência: [sprint2_common_room.pcapng](../../../tests/evidencias/sprint2_common_room.pcapng). Captura de 10 frames, dos quais 5 SIP. Alice: `172.21.0.3:5080`; Kamailio: `172.21.0.2:5060` (UDP). Tempos relativos ao primeiro frame de cada captura; durações calculadas como diferença entre timestamps, não como duração interna de processamento.

## Sequência observada

```mermaid
sequenceDiagram
    participant A as Alice
    participant K as Kamailio
    A->>K: F1 INVITE + SDP (0.000000 s)
    K-->>A: F5 200 Joined Common Room (0.022872 s)
    A->>K: F6 ACK (0.049239 s)
    A->>K: F7 BYE (0.061126 s)
    K-->>A: F8 200 Left Common Room (0.067000 s)
```

## Transações e diálogo

| Pedido → resposta (frames) | CSeq | Call-ID | From-tag | To-tag (resposta) | Via branch do pedido | Δt (ms) |
|---|---|---|---|---|---|---:|
| 1 → 5 | `594 INVITE` | `xreuculjwbyqdwy@sipnet.alice` | `tydon` | `9f76b4df6d025ad7fb366811020e1c0a.36e44bab` | `z9hG4bKdwqmwlay` | 22.872 |
| 7 → 8 | `595 BYE` | `xreuculjwbyqdwy@sipnet.alice` | `tydon` | `9f76b4df6d025ad7fb366811020e1c0a.36e44bab` | `z9hG4bKcniflakj` | 5.873 |

- Diálogo confirmado: Call-ID `xreuculjwbyqdwy@sipnet.alice`, From-tag `tydon`, To-tag `9f76b4df6d025ad7fb366811020e1c0a.36e44bab`.
- Da resposta final INVITE (F5) até ao envio de BYE (F7): 0,038254 s; até à resposta ao BYE (F8): 0,044127 s. Intervalo INVITE–200 do BYE: 0,067000 s.
- ACK F6, CSeq `594 ACK`, branch `z9hG4bKgjvxppcm`: ACK de 2xx fora da transação INVITE.
- A tabela mede pedido → primeira resposta final observada; não mede o tempo de retenção da transação na implementação SIP.

## Resultado e limitações

Entrada e saída sinalizadas com sucesso pelo Kamailio. O INVITE contém SDP (porta de áudio 8888), mas a resposta 200 não contém SDP. Não há RTP nesta captura nem um segundo participante ou encaminhamento para um Focus externo. O diálogo SIP não demonstra uma sessão de média funcional. O cenário de dois participantes e mistura de áudio permanece planeado (ver [Connection State View](connection-state-view.md)).

## Validação PIN (evidência complementar)

[sprint2_pin_and_team_closed.pcapng](../../../tests/evidencias/sprint2_pin_and_team_closed.pcapng): Alice envia MESSAGE a `sip:validar@acme.operador`. PIN `9999` → 403 (F1–F2); notificação XML de escrita `isComposing` → 403 (F7–F8, não constitui uma tentativa manual de PIN); PIN `0000` → 200 (F9–F10).

| Pedido → resposta (frames) | CSeq | Call-ID | From-tag | To-tag (resposta) | Via branch do pedido | Δt (ms) |
|---|---|---|---|---|---|---:|
| 1 → 2 | `62 MESSAGE` | `hnmskjiznweaejo@sipnet.alice` | `adier` | `9f76b4df6d025ad7fb366811020e1c0a.816aa1d1` | `z9hG4bKvzvtqhpd` | 38.226 |
| 7 → 8 | `995 MESSAGE` | `nigduyngiptevwl@sipnet.alice` | `uxhzh` | `9f76b4df6d025ad7fb366811020e1c0a.eb72bafb` | `z9hG4bKlrcloydx` | 11.223 |
| 9 → 10 | `676 MESSAGE` | `dijlomioboxshdn@sipnet.alice` | `ksahz` | `9f76b4df6d025ad7fb366811020e1c0a.84f3bdfa` | `z9hG4bKcpnvtyjt` | 34.782 |

MESSAGE fora de diálogo não estabelece um diálogo SIP. Como Alice pertence a `acme.operador`, o teste valida as respostas ao PIN, não demonstra por si só o acesso de um utilizador de domínio externo.
