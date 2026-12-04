# Requisitos Funcionais — IGRS ConferenceControl

## 1. Introdução

Este documento apresenta os requisitos funcionais relativos aos serviços SIP do projeto ConferenceControl. O objetivo é definir as funcionalidades que o sistema deve disponibilizar para permitir o registo de utilizadores, a validação de domínios e a gestão de chamadas SIP.

## 2. Atores do sistema

- **Utilizador SIP:** cliente que pretende registar-se e realizar chamadas.
- **Servidor SIP (Kamailio):** recebe e processa os pedidos SIP, gere os registos e encaminha as chamadas.
- **Utilizador destinatário:** utilizador SIP que recebe uma chamada.

## 3. Requisitos funcionais

### RF01 — Registo de utilizadores SIP
O sistema deve permitir que um utilizador SIP se registe no servidor através de uma mensagem REGISTER. Após a validação do pedido, o servidor deve guardar a informação de contacto do utilizador.

**Critérios de aceitação:**
- O servidor recebe o pedido REGISTER.
- O registo válido é aceite.
- A informação do contacto fica guardada.
- O servidor envia uma resposta SIP adequada.

### RF02 — Deregisto de utilizadores SIP
O sistema deve permitir que um utilizador remova o seu registo através de uma mensagem REGISTER com expiração igual a zero.

**Critérios de aceitação:**
- O servidor recebe o pedido de deregisto.
- O contacto é removido ou atualizado na localização de registos.
- O servidor envia uma resposta adequada.

### RF03 — Validação de domínios
O sistema deve verificar se os pedidos SIP pertencem a um domínio autorizado, rejeitando pedidos provenientes de domínios não autorizados.

**Critérios de aceitação:**
- Os pedidos de domínios autorizados são aceites.
- Os pedidos de domínios não autorizados são rejeitados.
- O servidor envia uma resposta SIP adequada.

### RF04 — Estabelecimento de chamadas
O sistema deve permitir o estabelecimento de chamadas entre utilizadores SIP registados, através do encaminhamento correto das mensagens INVITE.

**Critérios de aceitação:**
- Um utilizador consegue iniciar uma chamada.
- O servidor encaminha o pedido INVITE para o destinatário correto.
- O destinatário recebe o pedido.
- A chamada pode ser estabelecida.

### RF05 — Terminação de chamadas
O sistema deve permitir terminar uma chamada SIP através de uma mensagem BYE.

**Critérios de aceitação:**
- O servidor processa o pedido BYE.
- A chamada é terminada corretamente.
- Os participantes recebem as respostas SIP adequadas.

### RF06 — Tratamento de destinatários não registados
O sistema deve identificar situações em que o destinatário de uma chamada não se encontra registado e responder adequadamente.

**Critérios de aceitação:**
- O servidor verifica a existência do destinatário.
- Se não existir registo, a chamada não é encaminhada para um contacto inexistente.
- O servidor envia uma resposta SIP adequada.

## 4. Resumo

Os requisitos definidos abrangem o registo e deregisto de utilizadores, a validação de domínios, o estabelecimento e terminação de chamadas e o tratamento de destinatários não registados.
