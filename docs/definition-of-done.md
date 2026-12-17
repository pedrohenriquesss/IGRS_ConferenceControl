# Definition of Done (DoD)

## 1. Objetivo

A Definition of Done (DoD) estabelece os critérios mínimos que uma tarefa deve cumprir para ser considerada concluída no projeto ConferenceControl.

O objetivo é garantir que todas as funcionalidades, documentos e restantes entregáveis apresentam um nível consistente de qualidade e estão preparados para integração e demonstração.

## 2. Critérios Gerais

Uma tarefa só pode ser considerada concluída quando:

- [ ] O trabalho corresponde ao objetivo descrito na respetiva GitHub Issue.
- [ ] Os requisitos e critérios de aceitação associados foram cumpridos.
- [ ] A implementação está concluída, quando aplicável.
- [ ] O código está organizado e não contém erros conhecidos que impeçam o funcionamento.
- [ ] Foram realizados os testes adequados à tarefa.
- [ ] Os resultados dos testes foram verificados.
- [ ] Não existem erros críticos ou bloqueadores por resolver.
- [ ] As alterações foram revistas por pelo menos outro elemento da equipa, quando aplicável.
- [ ] As alterações foram integradas na branch definida pela equipa.
- [ ] A documentação foi atualizada, quando necessário.
- [ ] A GitHub Issue e o cartão Trello foram atualizados.
- [ ] A tarefa pode ser demonstrada ou o respetivo resultado pode ser verificado.

## 3. Critérios Específicos para Código

As tarefas relacionadas com implementação devem cumprir adicionalmente os seguintes critérios:

- [ ] O código segue a organização e as convenções adotadas no projeto.
- [ ] A funcionalidade respeita os requisitos definidos.
- [ ] Os pedidos e respostas SIP são processados corretamente, quando aplicável.
- [ ] Os erros e situações inesperadas são tratados adequadamente.
- [ ] Não são incluídas credenciais, palavras-passe ou outros dados sensíveis no repositório.
- [ ] Foram realizados testes que validam o comportamento implementado.
- [ ] A funcionalidade foi integrada sem provocar regressões conhecidas nas funcionalidades existentes.

## 4. Critérios Específicos para Documentação

As tarefas de documentação devem cumprir os seguintes critérios:

- [ ] O documento está guardado na pasta correta do repositório.
- [ ] O conteúdo está atualizado e é consistente com a implementação e os requisitos.
- [ ] A informação está organizada e é compreensível.
- [ ] Os diagramas apresentam os componentes e interações relevantes.
- [ ] As decisões técnicas estão justificadas.
- [ ] As referências a requisitos e funcionalidades estão corretas.
- [ ] O documento foi revisto por pelo menos um elemento da equipa.

## 5. Critérios Específicos para Testes

As tarefas relacionadas com testes devem cumprir os seguintes critérios:

- [ ] O objetivo do teste está identificado.
- [ ] Estão definidos os passos necessários para executar o teste.
- [ ] O resultado esperado está documentado.
- [ ] O teste foi executado no ambiente adequado, quando possível.
- [ ] O resultado obtido foi registado.
- [ ] Os testes reprovados deram origem a uma correção ou a uma Issue para acompanhamento.

Um teste que ainda não tenha sido executado não pode ser marcado como aprovado.

## 6. Revisão e Integração

Antes de fechar uma tarefa de implementação:
1. O responsável verifica se todos os critérios de aceitação foram cumpridos.
2. Outro elemento da equipa revê as alterações, quando aplicável.
3. São executados os testes necessários.
4. As alterações são integradas no repositório.
5. A documentação relacionada é atualizada.
6. A Issue é fechada apenas quando os critérios de conclusão estão satisfeitos.

## 7. Responsabilidades

Todos os elementos da equipa são responsáveis por cumprir a Definition of Done nas tarefas que lhes estão atribuídas.

O responsável pela tarefa deve:
- Verificar os critérios de conclusão.
- Registar os resultados dos testes.
- Atualizar a documentação e a Issue.
- Comunicar problemas ou tarefas pendentes.

Os restantes elementos devem colaborar na revisão e validação do trabalho.

## 8. Aplicação aos Sprints

A Definition of Done aplica-se aos dois Sprints:

- **Sprint 1:** aplica-se às tarefas de planeamento, requisitos, arquitetura, diagramas, modelo GRL, preparação dos testes e funcionalidades iniciais.
- **Sprint 2:** aplica-se às tarefas de implementação, integração, testes, correção de erros e preparação da entrega final.

Os critérios são comuns aos dois Sprints, embora alguns sejam aplicáveis apenas a determinados tipos de tarefa.

## 9. Regra Final

Uma tarefa não é considerada concluída apenas porque o código foi escrito ou o documento foi criado.

Só pode ser marcada como **Done** quando os critérios aplicáveis desta Definition of Done forem cumpridos e o resultado puder ser verificado.