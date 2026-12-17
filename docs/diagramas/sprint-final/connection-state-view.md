
# Connection State View — Conferências RTP

## Sala comum

```mermaid
flowchart TD
    S0["S0 - Sem participantes"]
    S1["S1 - Alice ligada ao Focus por RTP"]
    S2["S2 - Alice e Bob ligados ao Focus por RTP"]
    S3["S3 - Apenas Bob ligado por RTP"]

    S0 -->|Alice entra| S1
    S1 -->|Bob entra| S2
    S2 -->|Alice sai| S3
    S3 -->|Bob sai| S0
```

## Sala de equipa

```mermaid
flowchart TD
    S0["S0 - Sala fechada"]
    S1["S1 - Lider ligado ao Focus por RTP"]
    S2["S2 - Lider e Bob ligados ao Focus por RTP"]

    S0 -->|Lider abre a sala| S1
    S1 -->|Pedido aprovado| S2
    S1 -->|Pedido rejeitado| S1
    S2 -->|Bob sai| S1
    S1 -->|Lider sai| S0
```

## Ligações de média

| Estado | Líder - Focus | Bob - Focus |
|---|---|---|
| S0 | Inativa | Inativa |
| S1 | RTP bidirecional | Inativa |
| S2 | RTP bidirecional | RTP bidirecional |

Cada participante autorizado estabelece uma ligação
de média com o Focus.

O Focus é responsável pela gestão da conferência
e pela distribuição da média pelos participantes.

O Kamailio controla a sinalização SIP.
O percurso efetivo dos pacotes RTP deverá ser
confirmado através da captura de tráfego.

## Validação

Modelo conceptual dos estados esperados.
A validação experimental requer a identificação
dos endereços, portos RTP e momentos de
estabelecimento e terminação das ligações.
