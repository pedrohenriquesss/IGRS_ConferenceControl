# Diagramas de Estados - ConferenceControl 2.0

Este documento reúne os diagramas de estados que formalizam os *Acceptance Criteria* do serviço suplementar **ConferenceControl 2.0** (registo/deregisto, validação por PIN, sala de conferência comum e sala de conferência de equipa).

---

## 1. Registo e Deregisto SIP

```mermaid
stateDiagram-v2
    [*] --> Not_Registered

    Not_Registered --> Not_Registered : REGISTER (To != *@acme.operador) / 403 Forbidden
    Not_Registered --> Not_Registered : REGISTER (expires == 0) / 200 OK
    Not_Registered --> Registered : REGISTER (To == *@acme.operador && expires > 0) / 200 OK

    Registered --> Registered : REGISTER (To == *@acme.operador && expires > 0) / 200 OK (atualiza contacto)
    Registered --> Not_Registered : REGISTER (expires == 0) / 200 OK (deregisto)
```

---

## 2. Validação de Acesso por PIN (`SIP MESSAGE`)

```mermaid
stateDiagram-v2
    [*] --> Aguardar_PIN

    Aguardar_PIN --> Validado : MESSAGE sip:validar@acme.operador (corpo == "0000") / 200 OK
    Aguardar_PIN --> Rejeitado : MESSAGE sip:validar@acme.operador (corpo != "0000") / 403 Forbidden

    Validado --> [*]
    Rejeitado --> Aguardar_PIN : nova tentativa
```

---

## 3. Sala de Conferência Comum (`sip:common@acme.operador`)

```mermaid
stateDiagram-v2
    [*] --> Disponivel

    Disponivel --> Disponivel : INVITE (domínio != acme.operador) / 403 Forbidden
    Disponivel --> Em_Conferencia : INVITE (domínio == acme.operador) / encaminha para Focus (200 OK)

    Em_Conferencia --> Em_Conferencia : INVITE (domínio == acme.operador) / adiciona participante
    Em_Conferencia --> Em_Conferencia : INVITE (domínio != acme.operador) / 403 Forbidden
    Em_Conferencia --> Em_Conferencia : BYE (restam participantes) / 200 OK
    Em_Conferencia --> Disponivel : BYE (último participante) / 200 OK
```

---

## 4. Sala de Conferência de Equipa (`sip:team@acme.operador`)

```mermaid
stateDiagram-v2
    [*] --> Fechada

    Fechada --> Fechada : INVITE (domínio != acme.operador) / 403 Forbidden
    Fechada --> Fechada : INVITE (utilizador != leader) / 503 Service Unavailable
    Fechada --> Aberta : INVITE (leader@acme.operador) / encaminha para Focus (200 OK)

    Aberta --> Aberta : INVITE (domínio != acme.operador) / 403 Forbidden
    Aberta --> Aguardar_Aprovacao : INVITE (utilizador acme.operador != leader) / envia SIP MESSAGE ao leader

    Aguardar_Aprovacao --> Aberta : Resposta do leader == "#" / encaminha INVITE para Focus (200 OK)
    Aguardar_Aprovacao --> Aberta : Resposta do leader == "*" / envia rejeição ao utilizador (603/403)

    Aberta --> Aberta : BYE (participante != leader) / 200 OK
    Aberta --> Fechada : BYE (leader@acme.operador, último a sair) / 200 OK
```