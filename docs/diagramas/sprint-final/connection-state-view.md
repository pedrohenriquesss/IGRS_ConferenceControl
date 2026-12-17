# Connection State View — estados lógicos e média observada

## Limitação da implementação

Os testes demonstram o plano de controlo SIP em Kamailio/Python. Não foi identificado um Focus de média funcional nem distribuição de áudio entre participantes. Há, contudo, tráfego RTP/RTCP originado pelos terminais. A visão planeada de conferência bidirecional não deve ser confundida com esse tráfego unidirecional observado.

Evidências: [sprint2_common_room.pcapng](../../../tests/evidencias/sprint2_common_room.pcapng) e [sala_equipa.pcapng](../../../tests/evidencias/sala_equipa.pcapng).

## Estados lógicos observados

```mermaid
flowchart TD
    C0[Comum: vazia] -->|F1/F5 INVITE/200| C1[Comum: Alice admitida]
    C1 -->|F7/F8 BYE/200| C0
    T0[Equipa: fechada] -->|F19/F20 INVITE/200| T1[Equipa: líder]
    T1 -->|F3708/F3712 INVITE/202| T2[Pedido Alice pendente]
    T2 -->|F9979/F9988 rejeição| T1
    T1 -->|F12909/F12910 novo pedido| T3[Pedido Alice pendente]
    T3 -->|F14474/F14476 aprovação| T4[Líder e Alice admitidos]
    T4 -->|F20430/F20431 BYE líder recusado| T4
    T4 -->|F23473/F23474 Alice sai| T1
    T1 -->|F23477 novo INVITE líder| T1
    T1 -->|F23528/F23530 BYE/200| T0
```

Os estados acima representam autorização e presença lógica, não ligações RTP ativas. F1–F8 pertencem à captura da sala comum; os restantes à captura da sala de equipa.

## Ligações de média realmente observadas

Na sala comum, a resposta F5 não contém SDP; não foi encontrado RTP na captura.

Na sala de equipa, o SDP de F20, F3712, F12910 e F23478 anuncia `c=IN IP4 172.21.0.2`, `m=audio 40000 RTP/AVP 0`, `a=rtpmap:0 PCMU/8000` e `a=inactive`. Apesar da indicação de inatividade, os terminais emitem RTP para esse destino. Não foram observados fluxos RTP de retorno nem entre terminais.

```mermaid
flowchart LR
    L[Líder 172.21.0.4] -->|RTP UDP 7776 para 40000| K[Kamailio 172.21.0.2]
    A[Alice 172.21.0.3] -->|RTP UDP 8888 para 40000| K
    K -.->|ICMP porto inacessível| L
    K -.->|ICMP porto inacessível| A
```

| Fluxo observado | Pacotes | Primeiro frame / tempo (s) | Último frame / tempo (s) |
|---|---:|---|---|
| Líder → Kamailio RTP (7776 → 40000) | 12143 | F24 / 38.044825 | F23529 / 489.660829 |
| Alice → Kamailio RTP (8888 → 40000) | 10692 | F3725 / 109.878112 | F23475 / 339.253951 |
| Líder → Kamailio RTCP (7777 → 40001) | 43 | F21 / 38.024732 | F23531 / 489.677537 |
| Alice → Kamailio RTCP (8889 → 40001) | 38 | F3721 / 109.857292 | F23476 / 339.270370 |

Contagem baseada nos cabeçalhos UDP/RTP v2 e RTCP, incluindo os vários períodos de emissão na captura; os intervalos não implicam transmissão contínua. Foram observados 479 ICMP Destination Unreachable / Port Unreachable (254 para o líder, 225 para Alice). A emissão de RTP começa mesmo antes da aprovação de Alice, não demonstrando admissão efetiva de média. A porta de origem RTP do líder observada é 7776, embora a oferta SDP anuncie 7777.

## Evolução das ligações de média (Connection State View)

```mermaid
flowchart TB
    subgraph S0[Estado 0 — sem participantes]
        L0[Líder] ---|Sem média| F0[Focus não demonstrado]
        A0[Alice] ---|Sem média| F0
    end
    subgraph S1[Estado 1 — líder entra]
        L1[Líder] -->|RTP emitido| K1[Kamailio:40000]
        A1[Alice] -.- K1
    end
    subgraph S2[Estado 2 — Alice pede entrada]
        L2[Líder] -->|RTP emitido| K2[Kamailio:40000]
        A2[Alice] -->|RTP emitido antes da decisão| K2
    end
    subgraph SR[Estado R — rejeição lógica]
        LR[Líder] -->|RTP emitido| KR[Kamailio:40000]
        AR[Alice] -->|RTP ainda emitido até BYE| KR
    end
    subgraph S3[Estado 3 — aprovação lógica]
        L3[Líder] -->|RTP emitido| K3[Kamailio:40000]
        A3[Alice] -->|RTP emitido| K3
    end
    subgraph S4[Estado 4 — Alice sai]
        L4[Líder] -.- K4[Kamailio:40000]
        A4[Alice] -.- K4
    end
    subgraph S5[Estado 5 — sala encerrada]
        L5[Líder] -.- K5[Sem média funcional]
        A5[Alice] -.- K5
    end
```

As setas sólidas representam envio de pacotes, não receção por um serviço de média funcional. O primeiro BYE do líder foi recusado e o terminal deixou de emitir nesse diálogo; o novo INVITE do líder originou uma breve nova emissão antes do BYE final. A saída da Alice e, posteriormente, o encerramento pelo líder terminam os estados lógicos; não foi demonstrado um canal de áudio bidirecional em nenhum estado.

## Arquitetura de média planeada (não implementada/validada nas evidências)

```mermaid
flowchart LR
    A[Alice] <-->|RTP planeado| F[Focus / misturador RTP]
    B[Outro participante ou líder] <-->|RTP planeado| F
```

Para validar este último modelo seria necessário integrar um Focus funcional e demonstrar negociação SDP válida, RTP nos dois sentidos e distribuição de áudio. A captura existente não permite declarar esse requisito concluído.
