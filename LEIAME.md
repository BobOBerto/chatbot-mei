# Chatbot MEI

Projeto desenvolvido para o **Programa de Estágio da FMU**.

## Sobre o projeto

Este projeto será um **chatbot baseado em RAG** (*Retrieval-Augmented Generation*, ou Geração Aumentada por Recuperação) para responder dúvidas sobre o **MEI (Microempreendedor Individual)** e temas relacionados à **Receita Federal**.

Em vez de depender apenas do conhecimento interno de um modelo de linguagem, o chatbot vai:

1. **Recuperar** trechos relevantes de documentos oficiais (legislação, manuais e orientações da Receita Federal e do Portal do Empreendedor);
2. **Gerar** respostas com base nesses trechos, citando as fontes sempre que possível.

## Exemplos de perguntas

- Como faço para me formalizar como MEI?
- Qual é o limite de faturamento anual do MEI?
- Como emitir o DAS e o que acontece se eu atrasar o pagamento?
- Quando e como entregar a Declaração Anual (DASN-SIMEI)?

## Status

🚧 Em fase inicial de desenvolvimento.

## Configuração

Chaves de API e outras configurações sensíveis devem ficar em um arquivo `.env` na raiz do projeto. Esse arquivo é ignorado pelo Git e **nunca** deve ser versionado.
