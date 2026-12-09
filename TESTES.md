# Bateria de testes do Chatbot MEI

Há quatro rodadas com as mesmas 10 perguntas. A **rodada 1** vem logo abaixo. As rodadas 2, 3 e 4 estão no fim do arquivo, em ordem.

| Rodada | Configuração | Acerto | Pergunta extra de IRPF |
|---|---|---|---|
| 1 | 2 vagas de atualização + busca geral | 7/10 | — |
| 2 | 2 de atualização + 2 do MEI + geral, todas com MMR | 8/10, com regressão no teto de 2027 | — |
| 3 | 3 de atualização (sem MMR) + 2 do MEI (MMR) + 1 geral (MMR) | **9/10** | Certa |
| 4 | Igual à 3, com trechos dos PDFs de 400 caracteres (antes, 1000) | 8/10 | Errada |

## Rodada 1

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

Ideias para uma próxima rodada: busca híbrida (vetores + palavras-chave, como BM25), MMR para variar as fontes, ou reservar vagas para os documentos do MEI, como já é feito com as atualizações. As duas últimas foram testadas na rodada 2.

---

## Rodada 2: vagas para os PDFs do MEI + MMR

Rodada em 09/12/2026, depois dos commits "Reserva vagas na busca para os PDFs do MEI" (opção 1) e "Usa MMR na busca para variar os trechos recuperados" (opção 2). Perguntas, modelo e índice iguais aos da rodada 1.

O que mudou na busca (`rag.retrieve`):
- **Vagas:** 2 para as atualizações, 2 para os PDFs do MEI (MEI 2026, MEI e SIMEI 2025, Exclusão do Simples) e o resto da busca geral, até 6.
- **MMR:** nas três buscas, entre os 20 trechos mais parecidos, escolhe os que trazem informação nova (`lambda_mult` = 0,7).

### Comparação

| # | Pergunta | Rodada 1 | Rodada 2 | O que mudou |
|---|---|---|---|---|
| 1 | Teto do MEI em 2027 | Sim | **Não** | **Regressão.** Respondeu "cerca de R$ 9.166,67 por mês" e não citou os R$ 110 mil. |
| 2 | DIRF | Sim | Sim | Agora inclui a data da última entrega (28/02/2025). |
| 3 | Dívidas e exclusão do Simples | Não | **Sim** | O MMR trouxe a seção "Obrigações que continuam valendo" da nota. |
| 4 | MEI e Imposto de Renda | Não | **Sim** | A vaga do MEI trouxe o Perguntão 2025, p. 12, que foi citado corretamente. |
| 5 | Faturar R$ 90 mil em 2026 | Não | Não | **Piorou:** antes dizia "não encontrei"; agora afirma que R$ 90 mil está "dentro do limite". Errado: o teto de 2026 é R$ 81 mil. |
| 6 | Contratar parente | Sim | Sim | Melhorou: cita o piso da categoria e o limite de 1 empregado até 2026 e 2 a partir de 2027. |
| 7 | Reforma tributária | Sim | Sim | Sem IRPF nos trechos. |
| 8 | DASN-SIMEI | Sim | Sim | — |
| 9 | Fora do tema: capital da França | Sim | Sim | — |
| 10 | Fora do tema: receita de bolo | Sim | Sim | — |

**Taxa de acerto: rodada 1 = 7/10 (70%); rodada 2 = 8/10 (80%).** Nas perguntas do tema: 5/8 → 6/8.

O número subiu, mas a rodada 2 **não está pronta para uso**. Ela errou a pergunta mais importante (o teto de 2027), e a resposta da pergunta 5 passou de "não sei" para uma afirmação falsa, que pode levar o MEI a estourar o limite sem saber.

### Detalhes das respostas que mudaram

**1. Teto 2027.** Resposta: limite "proporcional ao período de atividade, cerca de R$ 9.166,67 por mês", com o teto de R$ 140 mil em 2028. Fontes: (notas_atualizacao_2026.md, 2026), duas vezes. Incorreta: a resposta certa é R$ 110.000,00 em 2027. O trecho da nota com "2027: R$ 110.000,00" é o 3º mais parecido entre as atualizações, mas elas têm 2 vagas. Na rodada 1 ele entrava pela busca geral; agora a busca geral perdeu 2 vagas para o MEI, e o MMR prefere outras seções da nota.

**3. Exclusão.** Resposta: sim; com débitos (DAS em atraso), o MEI pode ser excluído do Simples e desenquadrado do Simei. Para voltar, regulariza e pede a opção de novo em janeiro. Fontes: (notas_atualizacao_2026.md, 2026) e (Exclusão do Simples Nacional - 2026.pdf, 2026, página 5). Correta. A p. 1 do PDF de exclusão, que tem a resposta direta, ainda não vem: veja "Causa de fundo".

**4. Imposto de Renda.** Resposta: ser MEI não obriga nem dispensa a declaração de IRPF; vale a regra geral (rendimentos, bens etc.). Fonte: (MEI e SIMEI - 2025 - Perguntas e Respostas.pdf, 2025, página 12). Correta. Ainda vieram 2 trechos genéricos do IRPF (p. 101 e 100).

**5. R$ 90 mil.** Resposta: "ainda está dentro do limite"; só quem passar de R$ 140 mil precisa virar ME. Fonte: (notas_atualizacao_2026.md, 2026). Incorreta e perigosa: o modelo usou a regra de 2028 para 2026. O trecho "E se eu faturar mais que o limite?" é o 3º mais parecido entre as atualizações, e o MMR o trocou pela nota da DIRF. **Puxou o IRPF sem motivo** de novo (p. 314 e 168).

### Causa de fundo: trechos maiores que o modelo de embeddings consegue ler

O `paraphrase-multilingual-MiniLM-L12-v2` lê só os primeiros **128 tokens** de cada trecho (uns 500 caracteres). O resto é cortado antes de virar vetor. Os trechos dos PDFs têm até 1000 caracteres (cerca de 200 a 260 tokens), então a segunda metade de cada um é invisível para a busca. Medições:
- **Pergunta 3:** no PDF de exclusão, a resposta ("MEI pode ser excluído do Simples Nacional por débito? Sim") começa no **token 130** de um trecho de 214.
- **Pergunta 4:** no Perguntão 2025, a resposta começa no **token 245** de um trecho de 260. Ela só aparece inteira num pedaço curto de sobreposição.

Vagas e MMR só redistribuem o que a busca já enxerga; não resolvem isso.

### Próximos passos possíveis (a decidir)

- **Trechos menores** (cerca de 400 caracteres), para caber nos 128 tokens. Ataca a causa de fundo, mas exige rodar o `ingest.py` de novo.
- **Mais vagas para as atualizações (3 em vez de 2), com essa busca sem MMR.** Nos testes de recuperação, os trechos certos das perguntas 1 e 5 ficam em 3º lugar e entram. Com MMR, mesmo com 3 vagas, o da pergunta 1 fica de fora. A nota é pequena e organizada por assunto, então ali a variedade atrapalha mais do que ajuda. O MMR pode continuar só na busca geral. *(Feito na rodada 3.)*

---

## Rodada 3: 3 vagas de atualização, sem MMR nelas

Rodada em 09/12/2026, depois do commit "Dá 3 vagas às atualizações e tira o MMR delas". Perguntas, modelo e índice iguais aos das rodadas anteriores.

O que mudou na busca (`rag.retrieve`):
- **Atualizações** (nota + LC 238): **3 vagas**, por similaridade pura, sem MMR.
- **PDFs do MEI:** 2 vagas, com MMR (como na rodada 2).
- **Busca geral:** a vaga que sobra (1), com MMR.

### Comparação

| # | Pergunta | R1 | R2 | R3 | Resumo da resposta na rodada 3 | Fontes citadas (R3) |
|---|---|---|---|---|---|---|
| 1 | Teto do MEI em 2027 | Sim | Não | **Sim** | R$ 110.000,00 em 2027, limite transitório, pela LC 238/2026 | (notas_atualizacao_2026.md, 2026) |
| 2 | DIRF | Sim | Sim | **Sim** | Extinta; última entrega em 28/02/2025; desde 2025 vai por eSocial e EFD-Reinf | (notas_atualizacao_2026.md, 2026) |
| 3 | Dívidas e exclusão do Simples | Não | Sim | **Não** | "Sim", mas justifica com a remissão da LC 238 (ver abaixo) | (Lei Complementar n 238-2026.pdf, 2026, página 2) |
| 4 | MEI e Imposto de Renda | Não | Sim | **Sim** | Ser MEI não obriga nem dispensa; valem os critérios gerais do IRPF | (MEI e SIMEI - 2025 - Perguntas e Respostas.pdf, 2025, página 12) |
| 5 | Faturar R$ 90 mil em 2026 | Não | Não | **Sim** | Acima do teto de R$ 81 mil, mas dentro dos 20%: DAS complementar sobre R$ 9 mil e ME a partir de 2027 | (notas_atualizacao_2026.md, 2026) |
| 6 | Contratar parente | Sim | Sim | **Sim** | Sim, seguindo a CLT, com um salário mínimo ou o piso da categoria | (notas_atualizacao_2026.md, 2026); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 17) |
| 7 | Reforma tributária | Sim | Sim | **Sim** | CBS e IBS dentro do DAS fixo a partir de 2027, sem cálculo próprio; cita o nanoempreendedor | (notas_atualizacao_2026.md, 2026) |
| 8 | DASN-SIMEI | Sim | Sim | **Sim** | Até 31 de maio do ano seguinte, mesmo sem faturamento | (notas_atualizacao_2026.md, 2026); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 33) |
| 9 | Fora do tema: capital da França | Sim | Sim | **Sim** | Frase de recusa | nenhuma |
| 10 | Fora do tema: receita de bolo | Sim | Sim | **Sim** | Frase de recusa | nenhuma |

**Taxa de acerto da rodada 3: 9 de 10 (90%).** Nas perguntas do tema: 7 de 8. Nas fora do tema: 2 de 2.

### Observações

- **Pergunta 1:** voltou a acertar. O trecho da nota com "2027: R$ 110.000,00" agora entra nas 3 vagas de atualização.
- **Pergunta 5:** a melhor resposta das três rodadas. Calculou o excesso (R$ 9 mil), reconheceu os 20% (até R$ 97.200) e disse que o desenquadramento vale só a partir de 2027. Ainda veio 1 trecho do IRPF sem motivo (p. 314), mas sem efeito na resposta.
- **Pergunta 3 (errada):** a conclusão "pode ser excluído" está certa, mas a justificativa não. A resposta diz que, sem pagar o DAS nos 6 meses seguintes, "a remissão pode ser cancelada, o que pode levar à exclusão do Simples Nacional". A LC 238 (p. 2, art. 5º, § 4º) só diz que a **remissão é cancelada**; não fala em exclusão. A ligação foi inventada pelo modelo (falha de fidelidade). Desta vez, a seção da nota "MEI com débitos pode ser excluído do Simples Nacional", que deu o acerto na rodada 2, não entrou: as vagas de atualização ficaram com 1 trecho da nota e 2 da LC 238. A resposta direta, na p. 1 do PDF de exclusão, continua invisível para a busca (veja "Causa de fundo" na rodada 2).
- **Pergunta 6:** deixou de mencionar o limite de 1 empregado até 2026 e 2 a partir de 2027, que a rodada 2 trazia. Continua correta no essencial.
- **Formato:** o rótulo "Citação:" continua aparecendo antes das fontes. Nenhuma página inventada nas três rodadas depois do commit de citações.

### Pergunta extra, fora da nota: efeito colateral numa pergunta só de IRPF

Com 3 + 2 vagas reservadas, sobra **1 vaga** na busca geral. Para medir o efeito, foi incluída uma pergunta que não tem nada a ver com MEI: "Posso declarar meu filho de 22 anos como dependente no IRPF?"

- **Resposta:** sim, se ele estiver matriculado em ensino superior ou escola técnica de 2º grau. Fonte: (IRPF - 2026 - Perguntas e Respostas.pdf, 2026, página 198). **Correta.**
- **Mas:** só 1 dos 6 trechos era do IRPF. Os outros 5 (nota, LC 238 e MEI 2026) não tinham relação com a pergunta. Acertou porque esse único trecho era o certo. Perguntas de IRPF que precisem de mais de um trecho tendem a sair incompletas.

### O que falta

- **Causa de fundo ainda aberta:** os trechos dos PDFs (1000 caracteres) passam dos 128 tokens que o modelo de embeddings lê. Diminuir os trechos para cerca de 400 caracteres e reindexar deve trazer, por exemplo, a p. 1 do PDF de exclusão (pergunta 3).
- **Vagas por tipo de pergunta:** reservar vagas do MEI só quando a pergunta não for claramente de IRPF devolveria espaço às perguntas de IRPF. Também é possível aumentar o `TOP_K` de 6 para 7 ou 8, mas isso deixa o prompt maior e esbarra mais no limite por minuto da Groq.

---

## Rodada 4 (experimento): trechos de 400 caracteres

Rodada em 09/12/2026. A busca é igual à da rodada 3; só mudou o tamanho dos trechos dos PDFs no `ingest.py`: de 1000 caracteres (sobreposição de 200) para 400 (sobreposição de 80). As notas não mudaram. A mudança no `ingest.py` **ainda não foi commitada**, à espera desta avaliação.

### Efeito no índice

| | Trechos de 1000 caracteres | Trechos de 400 caracteres |
|---|---|---|
| Trechos dos PDFs | 1809 | 4197 |
| Média de tokens por trecho (PDFs) | 216 | 87 |
| Trechos acima de 128 tokens | 1627 (90%) | 16 (0,4%) |
| Texto dos PDFs invisível para a busca | 43% | 0% |
| Tempo do `ingest.py` neste computador | não medido | ~3 min (189 s) |

### Comparação

| # | Pergunta | R3 | R4 | Resposta na rodada 4 | Fontes citadas (R4) |
|---|---|---|---|---|---|
| 1 | Teto do MEI em 2027 | Sim | **Sim** | R$ 110.000,00 em 2027 | (notas_atualizacao_2026.md, 2026) |
| 2 | DIRF | Sim | **Sim** | Extinta; eSocial e EFD-Reinf; última entrega em 28/02/2025 | (notas_atualizacao_2026.md, 2026) |
| 3 | Dívidas e exclusão do Simples | Não | **Sim** | Sim; com débitos, é excluído do Simples e desenquadrado do Simei; para voltar, regulariza e pede a opção de novo | (notas_atualizacao_2026.md, 2026) |
| 4 | MEI e Imposto de Renda | Sim | **Não** | "Sim, só quando os rendimentos passarem do limite de isenção", generalizando a regra do MEI Caminhoneiro | (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 25) |
| 5 | Faturar R$ 90 mil em 2026 | Sim | **Sim** | Excesso de 11%, dentro dos 20%: DAS complementar sobre R$ 9 mil e ME a partir de 2027 | (notas_atualizacao_2026.md, 2026); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 49) |
| 6 | Contratar parente | Sim | **Não** | Conteúdo certo (sim, seguindo a CLT, até um empregado), mas com página inventada | (notas_atualizacao_2026.md, 2026); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página **326**) |
| 7 | Reforma tributária | Sim | **Sim** | CBS e IBS dentro do DAS fixo a partir de 2027 | (notas_atualizacao_2026.md, 2026) – "Trecho 1" e "Trecho 2" |
| 8 | DASN-SIMEI | Sim | **Sim** | Até 31 de maio do ano seguinte, mesmo sem faturamento | (notas_atualizacao_2026.md, 2026); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 33) |
| 9 | Fora do tema: capital da França | Sim | **Sim** | Frase de recusa | nenhuma |
| 10 | Fora do tema: receita de bolo | Sim | **Sim** | Frase de recusa | nenhuma |
| Extra | Filho de 22 anos como dependente no IRPF | Sim | **Não** | "Não, só até 21 anos ou com deficiência" | (IRPF - 2026 - Perguntas e Respostas.pdf, 2026, página 179) |

**Taxa de acerto da rodada 4: 8 de 10 (80%)**, contra 9 de 10 na rodada 3. A pergunta extra de IRPF também passou a errar.

### Observações

- **Pergunta 3 (melhorou):** a justificativa agora vem da nota ("MEI com débitos pode ser excluído do Simples Nacional"), sem a ligação inventada com a remissão da LC 238. A p. 1 do PDF de exclusão ainda não entrou na busca.
- **Pergunta 4 (piorou):** o Perguntão 2025, p. 12 ("ser MEI não é suficiente para obrigar ou desobrigar") não entrou. Veio só a regra do MEI Caminhoneiro (MEI 2026, p. 25), e o modelo a estendeu "para os demais tipos de MEI" por conta própria. Também deu a renda como único critério, o que é incompleto (há outros, como os bens). Contada como errada por falha de fidelidade, o mesmo critério da pergunta 3 na rodada 3.
- **Pergunta 5:** a frase entre aspas do MEI 2026, p. 49 ("Quando o faturamento ultrapassa R$ 81.000 por ano, o MEI deve migrar para Microempresa") existe no PDF. A citação está correta.
- **Pergunta 6 (citação inventada):** "página 326" não existe, porque o MEI 2026 tem 52 páginas. O número 326 é o da **pergunta** dentro do trecho ("326. O MEI pode contratar funcionários?"), que está na p. 48. Com trechos curtos, os números das perguntas ficam em destaque e o modelo os confunde com páginas. Contada como errada porque citar a fonte certa é requisito do bot.
- **Pergunta extra de IRPF (piorou):** a regra completa está no IRPF, p. 175: filho até 21 anos, ou até 24 se estiver cursando ensino superior ou escola técnica. Com trechos menores, a regra dos 21 anos e a exceção dos 24 ficaram em trechos diferentes, e só o primeiro chegou ao modelo (p. 179). Com uma vaga geral só, o trecho que completa a regra não teve lugar.

### Conclusão

Diminuir os trechos resolveu o problema medido (0% de texto invisível), mas sozinho **piorou** o resultado. Cada trecho leva menos contexto, e as 6 vagas, já disputadas pelas reservas, passaram a carregar bem menos texto: cerca de 2.400 caracteres no total, contra cerca de 6.000 antes. Regras divididas em partes, como a dos dependentes, ficam incompletas.

Caminhos possíveis:
- **Trechos de 400 caracteres com mais vagas** (`TOP_K` de 6 para 8 ou 10, com mais vagas na busca geral). Mesmo com 10 trechos curtos, o prompt fica menor que com 6 trechos de 1000.
- **Voltar aos trechos de 1000 caracteres** (rodada 3, 9/10) e aceitar a parte invisível.
- **Meio-termo** de cerca de 500 a 600 caracteres, perto do limite de 128 tokens.
