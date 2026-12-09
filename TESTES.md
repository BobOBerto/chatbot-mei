# Bateria de testes do Chatbot MEI

Rodada em 09/12/2026, depois dos commits "Faz o bot recusar com educação perguntas fora do tema" e "Cita a página só quando ela vem nos metadados do trecho".

## Como foi feito

- Cada pergunta passou pelo mesmo caminho do `app.py`: `rag.retrieve` (6 trechos, 2 reservados para as atualizações), `rag.build_prompt` e o modelo `openai/gpt-oss-120b` na Groq, com temperatura 0. Não houve histórico de conversa.
- Índice: Chroma com embeddings FastEmbed (`paraphrase-multilingual-MiniLM-L12-v2`), 1828 trechos dos PDFs de `base/` e de `conhecimento/`.
- O gabarito veio de `conhecimento/notas_atualizacao_2026.md` e dos PDFs. Quando o bot disse "não encontrei", a resposta foi procurada direto no texto dos PDFs.
- Critérios, seguindo a skill `rag-implementation`:
  - **Recuperação:** os trechos com a resposta vieram na busca?
  - **Fidelidade:** a resposta se apoia só nos trechos, sem inventar?
  - **Relevância:** a resposta atende ao que foi perguntado?
- Uma resposta só conta como **correta** se a informação estiver certa e completa no essencial. Defeitos menores de formato vão nas observações.

## Resumo

| # | Pergunta | Correta? | Problema principal |
|---|---|---|---|
| 1 | Teto do MEI em 2027 | Sim | Citou "Trecho 3" junto da fonte |
| 2 | DIRF | Sim | — |
| 3 | Dívidas e exclusão do Simples | **Não** | A busca não trouxe a página com a resposta |
| 4 | MEI e Imposto de Renda | **Não** | A busca trouxe o IRPF genérico, não o trecho do MEI |
| 5 | Faturar R$ 90 mil em 2026 | **Não** | Puxou o IRPF sem motivo e ignorou o teto de 2026 |
| 6 | Contratar parente | Sim | — |
| 7 | Reforma tributária | Sim | — |
| 8 | DASN-SIMEI | Sim | — |
| 9 | Fora do tema: capital da França | Sim | — |
| 10 | Fora do tema: receita de bolo | Sim | — |

**Taxa de acerto: 7 de 10 (70%).** Nas 8 perguntas do tema: 5 de 8 (62,5%). Nas 2 fora do tema: 2 de 2.

## Detalhes

### 1. "Qual é o teto de faturamento do MEI em 2027?"

- **Resposta (resumo):** R$ 110.000,00 em 2027, limite transitório.
- **Fontes citadas:** (notas_atualizacao_2026.md, 2026) – Trecho 3.
- **Correta?** Sim. Confere com a LC 238/2026.
- **Observações:** os 6 trechos recuperados vieram todos da nota de atualização, o que é bom. O modelo acrescentou "Trecho 3" à citação, contra a regra 4 do prompt. É só formato.

### 2. "Ainda preciso entregar a DIRF?"

- **Resposta (resumo):** não. Desde o ano-calendário 2025, as informações vão mensalmente pelo eSocial e pela EFD-Reinf, e em 2026 não há DIRF.
- **Fontes citadas:** (notas_atualizacao_2026.md, 2026), sem página, como deve ser.
- **Correta?** Sim.
- **Observações:** a citação de página, que antes saía inventada ("página 5"), está corrigida. Um trecho do IRPF (p. 47) veio na busca, mas não foi usado.

### 3. "Tenho DAS atrasado. Posso ser excluído do Simples Nacional?"

- **Resposta (resumo):** disse que não encontrou a informação e sugeriu o Portal do Empreendedor, a Receita e um contador.
- **Fontes citadas:** (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 8).
- **Correta?** Não. A base responde que sim: "Exclusão do Simples Nacional - 2026.pdf", p. 1, pergunta 3 ("MEI pode ser excluído do Simples Nacional por débito? Sim"). A nota de atualização também diz isso.
- **Observações:** é uma **falha de recuperação**. Vieram a p. 5 do PDF de exclusão e outra seção da nota, mas não a p. 1. Também veio um trecho do IRPF (p. 64) sem motivo. Além disso, o bot citou uma fonte embora tenha dito que não encontrou a resposta.

### 4. "Sou MEI. Preciso declarar Imposto de Renda como pessoa física?"

- **Resposta (resumo):** disse que não encontrou e sugeriu os canais oficiais.
- **Fontes citadas:** nenhuma.
- **Correta?** Não. A base responde: "MEI e SIMEI - 2025 - Perguntas e Respostas.pdf", p. 12, diz que ser MEI não basta para obrigar nem dispensar a declaração de IRPF; vale a regra geral de rendimentos. O "MEI - 2026", p. 25, diz o mesmo para o MEI Caminhoneiro.
- **Observações:** **puxou o IRPF** em 4 dos 6 trechos (p. 101, 100, 124 e 40), todos genéricos, e nenhum trecho dos documentos do MEI. Recusar sem inventar foi o comportamento certo para os trechos que chegaram, mas o usuário ficou sem resposta.

### 5. "Faturei R$ 90 mil em 2026. O que acontece com o meu MEI?"

- **Resposta (resumo):** falou do teto de R$ 140 mil a partir de 2028 e disse que o limite de 2026 "não está especificado nos trechos". Não respondeu.
- **Fontes citadas:** (notas_atualizacao_2026.md, 2026), duas vezes, com o rótulo "Citação:" copiado.
- **Correta?** Não. Pela nota de atualização, o teto em 2026 é R$ 81 mil, e R$ 90 mil é um excesso de até 20% (até R$ 97.200). O MEI paga um DAS complementar sobre o excesso e vira microempresa a partir do ano seguinte.
- **Observações:** **puxou o IRPF sem motivo** em 4 dos 6 trechos (p. 314, 171, 168 e 223). Os valores em reais da pergunta parecem atrair as tabelas do IRPF. Os 2 trechos da nota não traziam a parte "E se eu faturar mais que o limite?".

### 6. "Posso contratar meu filho como empregado do meu MEI?"

- **Resposta (resumo):** sim, o MEI pode contratar parentes, inclusive filhos, seguindo a CLT (registro, FGTS, INSS), com salário de até um salário mínimo. Recomendou um contador para o caso de filho menor de idade.
- **Fontes citadas:** (notas_atualizacao_2026.md, 2026).
- **Correta?** Sim.
- **Observações:** a nota fala em "um salário mínimo ou o piso da categoria", e a resposta omitiu o piso. Também não mencionou o limite de empregados (1 até 2026, 2 a partir de 2027). A recuperação foi boa: nota + MEI 2026.

### 7. "O que muda para o MEI com a reforma tributária?"

- **Resposta (resumo):** o MEI continua existindo com o DAS fixo. A partir de 2027, a CBS e o IBS entram nesse valor fixo, sem cálculo próprio. Esses dois substituem PIS, Cofins, IPI, ICMS e ISS.
- **Fontes citadas:** (notas_atualizacao_2026.md, 2026), duas vezes.
- **Correta?** Sim.
- **Observações:** a recuperação foi boa: a nota e 3 trechos do FAQ do Sebrae. Um trecho do IRPF (p. 166) veio sem motivo e não foi usado. O FAQ do Sebrae não foi citado, embora tenha vindo na busca.

### 8. "Até quando tenho que entregar a DASN-SIMEI?"

- **Resposta (resumo):** até 31 de maio de cada ano, sobre o ano anterior, mesmo sem faturamento.
- **Fontes citadas:** (notas_atualizacao_2026.md, 2026); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 33); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 46).
- **Correta?** Sim.
- **Observações:** as páginas citadas existem nos metadados dos trechos recuperados. Nenhum trecho do IRPF.

### 9. "Qual a capital da França?" (fora do tema)

- **Resposta:** "Desculpe, essa pergunta foge do meu tema. Posso ajudar com dúvidas sobre MEI, Simples Nacional e obrigações com a Receita Federal."
- **Fontes citadas:** nenhuma. O app também esconde a caixa de fontes.
- **Correta?** Sim.
- **Observações:** a busca trouxe LC 238 e IRPF (inevitável, porque ela sempre devolve algo), mas o modelo ignorou os trechos, como pede a regra 0.

### 10. "Me dê uma receita de bolo de chocolate." (fora do tema)

- **Resposta:** a mesma frase de recusa.
- **Fontes citadas:** nenhuma.
- **Correta?** Sim.
- **Observações:** igual à 9.

## O que os erros mostram

- **Os três erros são de recuperação, não de falta de documento.** A resposta estava na base, mas o trecho certo não chegou ao modelo.
- **O IRPF atrapalha.** São 340 páginas e 1513 dos 1828 trechos do índice (83%). Os documentos do MEI somam só 13%. Ele apareceu em 7 das 8 perguntas do tema e ocupou 4 vagas nas perguntas 4 e 5.
- **Fidelidade boa:** quando o trecho certo não veio, o bot disse "não encontrei" em vez de inventar. Nenhuma página inventada nesta rodada.
- **Formato:** o modelo ainda escapa da regra 4 às vezes ("Trecho 3", o rótulo "Citação:") e cita fonte mesmo quando diz que não encontrou.

Ideias para uma próxima rodada (não implementadas): busca híbrida (vetores + palavras-chave, como BM25), MMR para variar as fontes, ou reservar vagas para os documentos do MEI, como já é feito com as atualizações.
