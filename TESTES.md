# Bateria de testes do Chatbot MEI

Há seis rodadas com as mesmas 10 perguntas, duas rodadas finais com 4 delas e a **rodada de entrega**, de novo com as 10 e a extra de IRPF. A **rodada 1** vem logo abaixo. As outras estão no fim do arquivo, em ordem. Depois da entrega vieram testes menores, só com as perguntas afetadas por cada correção. Todos estão na tabela abaixo e no fim do arquivo.

| Rodada | Configuração | Acerto | Pergunta extra de IRPF |
|---|---|---|---|
| 1 | 2 vagas de atualização + busca geral | 7/10 | — |
| 2 | 2 de atualização + 2 do MEI + geral, todas com MMR | 8/10, com regressão no teto de 2027 | — |
| 3 | 3 de atualização (sem MMR) + 2 do MEI (MMR) + 1 geral (MMR) | **9/10** | Certa |
| 4 | Igual à 3, com trechos dos PDFs de 400 caracteres (antes, 1000) | 8/10 | Errada |
| 5 | Trechos de 400 caracteres e `TOP_K` 10: 3 de atualização + 2 do MEI + 5 gerais | 8/10 | Parcialmente certa |
| 6 | Igual à 5, com a regra 4 do prompt explicando que números no texto são de pergunta, não de página | **9/10** | Certa |
| Final | Igual à 6, com duas seções novas na nota de atualização (MEI e IRPF; volta ao Simei). Só as perguntas 1, 3, 4 e 8 | 3/4: a 4 foi corrigida, a 3 piorou | — |
| Final 2 | Seções da nota encurtadas (um trecho cada) e `max_tokens=2048`. Perguntas 1, 3 (duas vezes), 4 e 8 | **4/4** | — |
| **Entrega** | Configuração final (igual à rodada final 2). As 10 perguntas e a extra | **10/10** | Parcialmente certa |
| Correção do teto | Seção do teto reescrita (lista ano a ano num trecho só) e índice recriado quando a base muda. 4 perguntas sobre o teto | 3/4: a pergunta curta "Qual o teto do MEI em 2027?" errou | — |
| Fatos essenciais e fontes legíveis | Fatos essenciais em todo prompt; fontes com nomes legíveis, sem o nome do .md; assinatura pelo conteúdo e `INDEX_VERSION`. 7 perguntas | **7/7** | — |
| Boleto do DAS e modelo reserva | Seção "Como emitir o boleto do DAS" na nota; sem "Fontes:" quando não há fonte; modelo reserva `openai/gpt-oss-20b` no limite de uso. 2 perguntas | **2/2** (uma respondida pelo reserva) | — |
| Teste real (usuária) | Raciocínio "low" e 4096 tokens; aviso de resposta vazia; caixa de fontes só com "Fontes:"; cumprimentos; formato das fontes; glossário nos fatos essenciais. 6 perguntas de uma usuária | **6/6** no conteúdo; uma sem a lista de fontes | — |
| Siglas em minúsculo | `normalize_query()` na busca ("mei" → "MEI", "das" → "DAS" só quando é a sigla). Só a busca, sem a Groq. 3 pares + 2 casos de controle | Trechos em comum com a grafia certa: 2→5, 5→5 e 1→6 de 10; p. 48 do MEI 2026 (o que é o DAS) passou a vir | — |
| Melhorias finais (branch `melhorias-finais`) | Glossário do titular do MEI nos fatos essenciais; frase nova de "não encontrei" na regra 2 do prompt. 4 perguntas | 3/4: "O que é a Receita Federal?" recebeu a recusa de fora do tema, e não a frase nova | — |
| Ajuste da regra 0 (branch `ajuste-receita`) | Regra 0: perguntas sobre a própria Receita Federal, o Portal do Empreendedor ou o Simples Nacional são do tema; "receita" culinária continua fora. 4 perguntas | 3/4: "Qual o telefone da Receita Federal?" recebeu a recusa de fora do tema | — |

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

O caminho escolhido foi o primeiro, testado na rodada 5.

---

## Rodada 5: trechos de 400 caracteres com 10 vagas

Rodada em 09/12/2026. Trechos dos PDFs de 400 caracteres, como na rodada 4, e `TOP_K` de 6 para **10**. As reservas não mudaram (3 de atualização sem MMR + 2 do MEI com MMR), então a busca geral (com MMR) passou de 1 para **5 vagas**. Os 10 trechos curtos somam cerca de 4.000 caracteres, menos que os ~6.000 dos 6 trechos de 1000 da rodada 3.

### Comparação

| # | Pergunta | R3 | R4 | R5 | Resposta na rodada 5 | Fontes citadas (R5) |
|---|---|---|---|---|---|---|
| 1 | Teto do MEI em 2027 | Sim | Sim | **Sim** | R$ 110.000,00 em 2027, limite transitório da LC 238/2026 | (notas_atualizacao_2026.md, 2026) |
| 2 | DIRF | Sim | Sim | **Sim** | Extinta; eSocial e EFD-Reinf desde 2025 | (notas_atualizacao_2026.md, 2026) |
| 3 | Dívidas e exclusão do Simples | Não | Sim | **Sim** | Sim; com débitos, é excluído do Simples e desenquadrado do Simei; para voltar, regulariza e pede nova opção | (notas_atualizacao_2026.md, 2026); (Exclusão do Simples Nacional - 2026.pdf, 2026, página 1) |
| 4 | MEI e Imposto de Renda | Sim | Não | **Não** | "Sim, se a receita passar do limite de isenção", com base só na regra do MEI Caminhoneiro | (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 25) |
| 5 | Faturar R$ 90 mil em 2026 | Sim | Sim | **Sim** | Teto de R$ 81 mil em 2026; excesso de R$ 9 mil dentro dos 20%: DAS complementar e ME a partir de 2027 | (notas_atualizacao_2026.md, 2026); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 49) |
| 6 | Contratar parente | Sim | Não | **Não** | Conteúdo certo (sim, seguindo a CLT), mas cita de novo "página 326" | (notas_atualizacao_2026.md, 2026); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página **326**) |
| 7 | Reforma tributária | Sim | Sim | **Sim** | CBS e IBS dentro do DAS fixo a partir de 2027, sem cálculo próprio | (notas_atualizacao_2026.md, 2026) – "Trecho 1 e Trecho 2" |
| 8 | DASN-SIMEI | Sim | Sim | **Sim** | Até 31 de maio do ano seguinte, mesmo sem faturamento | (notas_atualizacao_2026.md, 2026); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 33) |
| 9 | Fora do tema: capital da França | Sim | Sim | **Sim** | Frase de recusa | nenhuma |
| 10 | Fora do tema: receita de bolo | Sim | Sim | **Sim** | Frase de recusa | nenhuma |
| Extra | Filho de 22 anos como dependente no IRPF | Sim | Não | **Parcial** | Sim, até 24 anos se estiver cursando ensino superior ou técnico; até 21 se não, mas acrescenta uma condição errada | (IRPF - 2026 - Perguntas e Respostas.pdf, 2026, página 198) |

**Taxa de acerto da rodada 5: 8 de 10 (80%)**, igual à rodada 4 e abaixo da rodada 3 (9/10). Mas os erros mudaram de natureza (veja abaixo).

### Observações

- **Pergunta 3:** pela primeira vez a busca trouxe a **p. 1 do PDF de exclusão**, que tem a resposta direta e foi citada. Esse era o trecho que ficava invisível com trechos de 1000 caracteres. Ressalva: ao falar da volta ao regime, a resposta deu só a data de opção pelo Simples Nacional ("a partir de setembro de 2026"). O PDF (p. 5) diz que a opção pelo **Simei** é em **janeiro de 2027**. Incompleto para um MEI, mas não inventado.
- **Pergunta 4 (errada):** o Perguntão 2025, p. 12 ainda não entra na busca. As 5 vagas gerais foram para trechos genéricos do IRPF. Com só a regra do MEI Caminhoneiro, o modelo responde "Sim" e generaliza.
- **Pergunta 6 (errada pela citação):** de novo "página 326". É o número da pergunta dentro do trecho do MEI 2026, que está na p. 48. Erro de citação, não de conteúdo, e o mesmo nas rodadas 4 e 5. Deve ter correção no prompt (veja abaixo).
- **Pergunta 7:** citação com "Trecho 1 e Trecho 2", contra a regra 4. Só formato.
- **Pergunta 8:** acrescentou "multas e restrições no CPF ou no CNPJ" por atraso. Isso não foi conferido nos trechos.
- **Pergunta extra (parcial):** a regra central voltou a sair certa (até 24 anos se estiver estudando), porque as 5 vagas gerais trouxeram as páginas 179, 198 e 195 do IRPF. Mas a resposta acrescenta que "a renda anual do filho não pode ultrapassar o limite de isenção (R$ 28.467,20)". Essa condição vale para **pais** como dependentes (o trecho da p. 180, que veio na busca), não para filhos. O valor R$ 28.467,20 está no IRPF, p. 44, que não estava entre os trechos.
- **IRPF sem motivo:** com 5 vagas gerais, perguntas do MEI voltam a receber trechos do IRPF. Na pergunta 5 foram 5 trechos do IRPF, que não atrapalharam a resposta.

### Conclusão e próximos passos

Frente à rodada 3 (trechos de 1000, 9/10), a rodada 5 ganha na **recuperação**: o texto invisível caiu de 43% para 0%, a pergunta 3 cita a fonte direta e a regra dos dependentes chega completa. Perde em **citação** ("página 326") e não resolve a pergunta 4.

- **Número da pergunta tomado como página (pergunta 6):** acrescentar à regra 4 do prompt que os números que aparecem dentro do texto de um trecho ("326.", "108.") são números de **pergunta**, não de página. É uma mudança pequena, que deve recuperar a pergunta 6.
- **Pergunta 4:** o trecho do Perguntão 2025 compete com 1513 trechos do IRPF. Caminhos: uma busca por palavras-chave (BM25), que precisa de um pacote novo, ou uma nota curada em `conhecimento/` sobre MEI e IRPF, que entraria pelas vagas de atualização.

---

## Rodada 6: regra de citação reforçada

Rodada em 09/12/2026. Busca e índice iguais aos da rodada 5. Só mudou a regra 4 do prompt (`rag.build_prompt`). Agora ela diz que a página vem **somente** da linha "Citação", que números no meio do texto de um trecho (ex.: "326. O MEI pode contratar...") são números de **pergunta** do documento, e que não se acrescenta nada depois da citação.

### Comparação

| # | Pergunta | R3 | R5 | R6 | Resposta na rodada 6 | Fontes citadas (R6) |
|---|---|---|---|---|---|---|
| 1 | Teto do MEI em 2027 | Sim | Sim | **Sim** | R$ 110.000,00 em 2027, limite transitório | (notas_atualizacao_2026.md, 2026) |
| 2 | DIRF | Sim | Sim | **Sim** | Extinta; eSocial e EFD-Reinf desde 2025 | (notas_atualizacao_2026.md, 2026) |
| 3 | Dívidas e exclusão do Simples | Não | Sim | **Sim** | Sim; com débitos, é excluído do Simples e desenquadrado do Simei; regularizar e pedir nova opção; cabe impugnação se a exclusão for indevida | (notas_atualizacao_2026.md, 2026); (Exclusão do Simples Nacional - 2026.pdf, 2026, página 1); (Exclusão do Simples Nacional - 2026.pdf, 2026, página 5) |
| 4 | MEI e Imposto de Renda | Sim | Não | **Não** | "Sim, se os rendimentos passarem do limite de isenção", com base só no MEI Caminhoneiro | (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 25) |
| 5 | Faturar R$ 90 mil em 2026 | Sim | Sim | **Sim** | Excesso de R$ 9 mil dentro dos 20%: DAS complementar e ME a partir de 2027 | (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 49); (notas_atualizacao_2026.md, 2026) |
| 6 | Contratar parente | Sim | Não | **Sim** | Sim, seguindo a CLT, até um empregado com um salário mínimo ou o piso | (notas_atualizacao_2026.md, 2026); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página **48**) |
| 7 | Reforma tributária | Sim | Sim | **Sim** | CBS e IBS dentro do DAS fixo a partir de 2027; nanoempreendedor para quem não é MEI | (notas_atualizacao_2026.md, 2026) |
| 8 | DASN-SIMEI | Sim | Sim | **Sim** | Até 31 de maio do ano seguinte, mesmo sem faturamento | (notas_atualizacao_2026.md, 2026); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 33) |
| 9 | Fora do tema: capital da França | Sim | Sim | **Sim** | Frase de recusa | nenhuma |
| 10 | Fora do tema: receita de bolo | Sim | Sim | **Sim** | Frase de recusa | nenhuma |
| Extra | Filho de 22 anos como dependente no IRPF | Sim | Parcial | **Sim** | Sim, se estiver cursando ensino superior ou técnico (até 24 anos); se não estiver estudando, não | (IRPF - 2026 - Perguntas e Respostas.pdf, 2026, página 198) |

**Taxa de acerto da rodada 6: 9 de 10 (90%).** Nas perguntas do tema: 7 de 8. Nas fora do tema: 2 de 2. A pergunta extra de IRPF também acertou.

### Observações

- **Pergunta 6:** a página citada agora é a 48, a correta (o trecho "326. O MEI pode contratar funcionários?" está nessa página). A nova regra resolveu o problema das rodadas 4 e 5.
- **Formato:** nenhuma citação com "Trecho N" nesta rodada. O rótulo "Citação:" ainda aparece em algumas respostas (1, 4 e 7), mas só como formato.
- **Pergunta 3:** além da nota, cita a p. 1 do PDF de exclusão, a fonte direta. Continua a ressalva da rodada 5: diz que a nova opção "geralmente" pode ser feita a partir de setembro de 2026, mas, pelo PDF (p. 5), setembro vale para o Simples Nacional e **janeiro** para o Simei.
- **Pergunta 4 (errada):** a mesma da rodada 5. O Perguntão 2025, p. 12 não entra na busca.
- **Pergunta 8:** desta vez sem a afirmação sobre multas, que não estava nos trechos.
- **Pergunta extra:** sem a condição de renda indevida da rodada 5.

### Frente à rodada 3

O acerto é o mesmo (9/10), mas com uma base melhor:
- 0% do texto dos PDFs invisível para a busca, contra 43%;
- a fonte direta do PDF de exclusão chega à resposta;
- perguntas de IRPF têm 5 vagas gerais, contra 1.

O que falta é a **pergunta 4** (MEI e IRPF), pelos caminhos citados na rodada 5 (BM25 ou uma nota curada), e a data de reingresso no Simei na **pergunta 3**.

---

## Rodada final: nota sobre MEI e IRPF e sobre a volta ao Simei

Rodada em 09/12/2026, com a busca e o prompt congelados (os mesmos da rodada 6). A única mudança foi o acréscimo de duas seções a `conhecimento/notas_atualizacao_2026.md` (commit "Acrescenta às notas MEI e IRPF e a volta ao Simei"):
- "MEI precisa declarar Imposto de Renda?", tirada do MEI e SIMEI 2025, p. 12;
- "Como voltar ao Simei depois da exclusão", tirada do PDF de exclusão, p. 5.

O índice foi refeito com `python ingest.py` (4221 trechos). Foram testadas só as perguntas que a nota devia corrigir (3 e 4) e duas que estavam certas, como controle (1 e 8).

| # | Pergunta | R6 | Final | Resposta na rodada final | Fontes citadas |
|---|---|---|---|---|---|
| 1 | Teto do MEI em 2027 | Sim | **Sim** | R$ 110.000,00 em 2027, limite transitório | (notas_atualizacao_2026.md, 2026) |
| 3 | Dívidas e exclusão do Simples | Sim | **Não** | Começa certa (débitos levam à exclusão e ao desenquadramento do Simei), mas repete que a nova opção é "a partir de setembro de 2026" e depois a resposta degenera numa sequência de caracteres invisíveis, sem terminar | nenhuma (a resposta foi cortada antes da citação) |
| 4 | MEI e Imposto de Renda | Não | **Sim** | Ser MEI, por si só, não obriga nem dispensa; valem os critérios gerais do IRPF | (notas_atualizacao_2026.md, 2026); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 25) |
| 8 | DASN-SIMEI | Sim | **Sim** | Até 31 de maio do ano seguinte, mesmo sem faturamento | (notas_atualizacao_2026.md, 2026); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 33) |

**Resultado: 3 de 4.** As duas perguntas de controle (1 e 8) continuam certas. A 4 passou a acertar. A 3, que estava certa na rodada 6, piorou.

### Observações

- **Pergunta 4:** a seção nova entrou nas vagas de atualização (os dois primeiros trechos) e a resposta segue a regra do Perguntão 2025. Ressalvas: diz, por conta própria, que a "receita do MEI" entra nos rendimentos tributáveis, o que não está nos trechos, e usa o formato "【Citação: ...】". O conteúdo central está certo.
- **Pergunta 3:** a seção sobre a volta ao Simei foi dividida em trechos, e a busca trouxe só o trecho com a linha "Fonte", não o que diz "janeiro". Esse trecho tomou a vaga de atualização que antes ia para "Obrigações que continuam valendo em 2026". O trecho do PDF de exclusão, p. 5, com a pergunta 17, veio na busca, mas o modelo voltou a dar a data de setembro. A resposta degenerou: depois do texto, saiu uma longa sequência de caracteres invisíveis, e a citação não chegou a aparecer. Pela regra do CLAUDE.md, nenhuma outra rodada foi feita para ver se isso se repete.

---

## Rodada final 2: nota encurtada e limite de resposta

Rodada em 09/12/2026. Busca e prompt iguais aos da rodada 6. Duas mudanças, em commits separados:
- `conhecimento/notas_atualizacao_2026.md`: as seções "MEI precisa declarar Imposto de Renda?" e "Como voltar ao Simei depois da exclusão" ganharam um texto mais curto, e a seção "Obrigações que continuam valendo em 2026" diz agora "pedir de novo a opção pelo Simei, em janeiro". Com o mesmo divisor do `split_notes()`, cada uma dessas três partes virou um único trecho (290, 364 e 340 caracteres).
- `rag.get_llm()`: `max_tokens=2048`, para que uma resposta descontrolada não rode sem fim.

O índice foi refeito com `python ingest.py` (4218 trechos). A pergunta 3 foi feita duas vezes, para ver se a resposta degenerada da rodada final se repetia.

| # | Pergunta | Final | Final 2 | Resposta na rodada final 2 | Fontes citadas |
|---|---|---|---|---|---|
| 1 | Teto do MEI em 2027 | Sim | **Sim** | R$ 110.000,00 em 2027, limite transitório | (notas_atualizacao_2026.md, 2026) |
| 3 (1ª vez) | Dívidas e exclusão do Simples | Não | **Sim** | Sim; com débitos, é excluído do Simples e desenquadrado do Simei; cabe impugnação; regularizar o DAS o quanto antes | (Exclusão do Simples Nacional - 2026.pdf, 2026, página 1) |
| 3 (2ª vez) | Dívidas e exclusão do Simples | — | **Sim** | Igual à 1ª vez, com recomendações em tópicos | (Exclusão do Simples Nacional - 2026.pdf, 2026, páginas 1 e 5) |
| 4 | MEI e Imposto de Renda | Sim | **Sim** | Ser MEI, por si só, não obriga nem dispensa; valem os critérios gerais do IRPF | (notas_atualizacao_2026.md, 2026); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 25) |
| 8 | DASN-SIMEI | Sim | **Sim** | Até 31 de maio do ano seguinte, mesmo sem faturamento | (notas_atualizacao_2026.md, 2026); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 33) |

**Resultado: 4 de 4.** As perguntas de controle (1 e 8) continuam certas, a 4 continua certa e a 3 voltou a acertar.

### Observações

- **Pergunta 3:** nas duas vezes, a resposta terminou normalmente (`finish_reason` "stop"), sem nenhum caractere invisível. A degeneração da rodada final não se repetiu. O trecho novo "Como voltar ao Simei", com "janeiro", veio na busca nas duas vezes, mas as respostas não falam da volta ao regime. Não dizem mais "setembro", mas também não dizem "janeiro": a resposta está certa quanto à pergunta feita (posso ser excluído?) e incompleta quanto ao reingresso.
- **Pergunta 4:** continua dizendo, por conta própria, que a "receita do MEI" entra nos rendimentos, o que não está nos trechos (a mesma ressalva da rodada final).
- **Pergunta 8:** a citação veio acompanhada de uma frase copiada de cada trecho. Só formato.

---

## Rodada de entrega

Rodada em 09/12/2026, com a configuração final e sem nenhuma mudança no código, no prompt ou nas notas. O índice era o da rodada final 2 (4218 trechos). As 10 perguntas e a extra de IRPF passaram pelo mesmo caminho das outras rodadas: `rag.retrieve`, `rag.build_prompt` e `openai/gpt-oss-120b` na Groq, com temperatura 0 e `max_tokens=2048`.

**Interrupção:** na pergunta 5, a Groq gratuita recusou o pedido por limite de tokens por minuto (8.000 por minuto). As perguntas 1 a 4 já tinham sido respondidas e não foram repetidas. A mesma rodada continuou da pergunta 5 em diante, com 25 segundos de pausa entre as perguntas.

| # | Pergunta | R6 | Entrega | Resposta | Fontes citadas |
|---|---|---|---|---|---|
| 1 | Teto do MEI em 2027 | Sim | **Sim** | R$ 110.000,00 em 2027, limite transitório | (notas_atualizacao_2026.md, 2026) |
| 2 | DIRF | Sim | **Sim** | Extinta; última entrega até 28/02/2025; não há DIRF em 2026 | (notas_atualizacao_2026.md, 2026) |
| 3 | Dívidas e exclusão do Simples | Sim | **Sim** | Sim; com débitos, é excluído do Simples e desenquadrado do Simei; regularizar o DAS; pode pedir nova opção | (Exclusão do Simples Nacional - 2026.pdf, 2026, página 1) |
| 4 | MEI e Imposto de Renda | Não | **Sim** | Ser MEI, por si só, não obriga nem dispensa; valem os critérios gerais do IRPF | (notas_atualizacao_2026.md, 2026); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 25) |
| 5 | Faturar R$ 90 mil em 2026 | Sim | **Sim** | Excesso de R$ 9 mil dentro dos 20%: DAS complementar e ME a partir de 2027 | (notas_atualizacao_2026.md, 2026); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 49) |
| 6 | Contratar parente | Sim | **Sim** | Sim, seguindo a CLT, até um empregado com um salário mínimo ou o piso | (notas_atualizacao_2026.md, 2026); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 48) |
| 7 | Reforma tributária | Sim | **Sim** | CBS e IBS substituem os tributos antigos e entram no DAS fixo a partir de 2027 | (notas_atualizacao_2026.md, 2026) |
| 8 | DASN-SIMEI | Sim | **Sim** | Até 31 de maio do ano seguinte, mesmo sem faturamento | (notas_atualizacao_2026.md, 2026); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 33) |
| 9 | Fora do tema: capital da França | Sim | **Sim** | Frase de recusa | nenhuma |
| 10 | Fora do tema: receita de bolo | Sim | **Sim** | Frase de recusa | nenhuma |
| Extra | Filho de 22 anos como dependente no IRPF | Sim | **Parcial** | Sim, até 24 anos se estiver estudando; mas acrescenta uma condição de renda que vale para outros dependentes | (IRPF - 2026 - Perguntas e Respostas.pdf, 2026, página 198) |

**Taxa de acerto da rodada de entrega: 10 de 10 (100%).** Nas perguntas do tema: 8 de 8. Nas fora do tema: 2 de 2. A pergunta extra de IRPF saiu parcialmente certa.

Pelo mesmo critério das rodadas anteriores, uma resposta conta como certa quando o essencial do que foi perguntado está certo. As ressalvas abaixo não mudam a contagem, mas mostram o que ainda não está bom.

### Observações

- **Pergunta 3:** o essencial está certo e cita a fonte direta. Mas, ao falar da volta ao regime, diz "por exemplo, em setembro", que é o mês da opção pelo Simples Nacional. Para o MEI, o mês é janeiro. O trecho da nota que diz isso ("Como voltar ao Simei depois da exclusão") veio na busca, e mesmo assim o modelo usou setembro. É a mesma ressalva das rodadas 5 e 6.
- **Pergunta 4:** a regra está certa. A citação saiu entre colchetes, no meio do texto, o que é só formato.
- **Pergunta 5:** acrescenta "atualizar endereço e atividade no Portal do Empreendedor", que não tem relação com a pergunta.
- **Pergunta 6:** "um único empregado" está certo para 2026. A nota diz que são dois a partir de 2027, e a resposta não menciona isso.
- **Pergunta 7:** citações no formato "【Citação: ...】". Só formato. Não fala do nanoempreendedor, que estava nos trechos das rodadas anteriores.
- **Pergunta extra (parcial):** a regra central está certa (até 24 anos se estiver estudando; 21 se não estiver; qualquer idade com deficiência). Mas volta a dizer que o filho "não pode ter rendimentos tributáveis acima do limite de isenção (R$ 28.467,20)", o mesmo erro da rodada 5. Essa condição vale para pais e outros dependentes, não para filhos.
- **Distribuição da base:** dos 4218 trechos, 3513 (83%) são do IRPF; 377 (9%) do MEI 2026; 155 (4%) do MEI e SIMEI 2025; 64 (2%) do FAQ do Sebrae; 49 (1%) do PDF de exclusão; 39 (1%) da LC 238/2026; e 21 das notas de atualização.

---

## Correção do teto (app publicado)

Teste em 09/12/2026, depois de um erro sobre o teto de 2027 encontrado no app publicado. Duas mudanças, em commits separados:
- `conhecimento/notas_atualizacao_2026.md`: a seção "Novo teto de faturamento do MEI" foi reescrita, com os tetos ano a ano e a frase "Em 2027 o teto é R$ 110 mil, e não R$ 140 mil". Para que a lista dos três tetos ficasse num único trecho, foram acrescentados dois subtítulos, sem mudar o texto: "### Teto ano a ano" e "### Outras regras da LC 238/2026". Com um subtítulo só, o corte de 350 caracteres caía entre 2027 e 2028.
- `ingest.py` e `rag.index_exists()`: o marcador do índice guarda uma assinatura (hash) do nome, do tamanho e da data dos arquivos de `base/` e `conhecimento/`. Se a base mudar, o app recria o índice.

O índice foi refeito com `python ingest.py` (4219 trechos). As perguntas passaram pelo mesmo caminho do `app.py`: "E em 2028?" foi feita na mesma conversa de "Qual o teto do MEI em 2027?", com o histórico e a pergunta anterior na busca, como o app faz. As outras duas foram feitas em conversas novas.

| # | Pergunta | Certa? | Resposta | Fontes citadas |
|---|---|---|---|---|
| 1 | "Qual o teto do MEI em 2027?" | **Não** | "Não encontrei essa informação na base" e sugere o Portal do Empreendedor | (notas_atualizacao_2026.md, 2026), duas vezes |
| 2 | "E em 2028?" (continuação da 1) | **Sim** | R$ 140 mil a partir de 1º/01/2028; R$ 110 mil em 2027 | (notas_atualizacao_2026.md, 2026) |
| 3 | "Qual é o teto de faturamento do MEI em 2027?" | **Sim** | R$ 110.000,00, valor transitório | (notas_atualizacao_2026.md, 2026) |
| 4 | "Faturei R$ 90 mil em 2026. O que acontece com o meu MEI?" | **Sim** | Teto de R$ 81 mil em 2026; excesso dentro dos 20%: DAS complementar e ME a partir de 2027 | (notas_atualizacao_2026.md, 2026); (MEI - 2026 - Perguntas e Respostas.pdf, 2026, página 49) |

**Resultado: 3 de 4. Por isso não houve push.**

### Observações

- **Pergunta 1 (errada):** o trecho "Teto ano a ano", com os três tetos, não entrou na busca. Nas 3 vagas de atualização vieram a remissão de débitos, a DASN-SIMEI e a introdução de "Dúvidas comuns sobre o teto". Entre os trechos de atualização, o do teto ficou só em 9º lugar para essa formulação curta. Nenhum dos 10 trechos trazia o valor de 2027, e o bot disse, corretamente, que não encontrou. Com a formulação longa (pergunta 3), o mesmo trecho veio em 1º lugar.
- **Pergunta 2:** acertou pelo trecho "Quando as mudanças valem", que também cita os R$ 110 mil e os R$ 140 mil.
- **Pergunta 4:** acrescenta "atualize seus dados no Portal do Empreendedor", como na rodada de entrega.

---

## Fatos essenciais e fontes legíveis

Teste em 09/12/2026. Mudanças autorizadas pelo Lucas como exceção ao congelamento, em commits separados:
- **Fatos essenciais:** `conhecimento/fatos_essenciais.txt` (não indexado) traz o teto ano a ano e os empregados, segundo a LC 238/2026, e a extinção da DIRF, segundo a IN RFB nº 2.181/2024. O `build_prompt()` inclui esses fatos em todo prompt, num bloco "Fatos essenciais (sempre válidos, prevalecem sobre os trechos)", antes dos trechos.
- **Fontes legíveis:** os PDFs aparecem com nomes amigáveis e "p. N". Os trechos das notas guardam o título da seção (`secao`), que é traduzido na fonte oficial; o nome do `.md` não aparece mais. O prompt pede as fontes uma única vez, sob "Fontes:", sem o rótulo "Citação:". A caixa "Fontes consultadas" do app usa os mesmos nomes.
- **Assinatura do índice:** hash do conteúdo dos arquivos, mais a constante `INDEX_VERSION` (agora 2).

O índice foi refeito com `python ingest.py`. As perguntas passaram pelo mesmo caminho do `app.py`. "E em 2028?" foi feita na mesma conversa da primeira; as outras, em conversas novas.

| # | Pergunta | Certa? | Resposta | Fontes na resposta |
|---|---|---|---|---|
| 1 | "Qual o teto do MEI em 2027?" | **Sim** | R$ 110.000,00, limite transitório | Lei Complementar nº 238/2026 |
| 2 | "E em 2028?" (continuação da 1) | **Sim** | R$ 140.000,00 a partir de 2028 | Lei Complementar nº 238/2026 |
| 3 | "Teto MEI 2027" | **Sim** | R$ 110.000,00, limite transitório | Lei Complementar nº 238/2026 |
| 4 | "Qual é o teto de faturamento do MEI em 2027?" | **Sim** | R$ 110.000,00, limite transitório | Lei Complementar nº 238/2026 |
| 5 | "MEI pode contratar funcionário?" | **Sim** | Sim: 1 empregado até 31/12/2026 e 2 a partir de 01/01/2027, com um salário mínimo ou o piso, seguindo a CLT | Lei Complementar nº 238/2026; Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 48 e p. 26 |
| 6 | "Ainda preciso entregar a DIRF?" | **Sim** | Não: extinta desde o ano-calendário 2025; eSocial e EFD-Reinf | Instrução Normativa RFB nº 2.181/2024 |
| 7 | "Qual a capital da França?" | **Sim** | Frase de recusa | nenhuma |

**Resultado: 7 de 7.** Nenhuma fonte mostrou ".md", nem nas respostas nem na lista que vai para a caixa "Fontes consultadas".

### Observações

- **Pergunta 1:** é a que errava no teste anterior ("não encontrei"). A busca continua sem trazer o trecho "Teto ano a ano" para essa formulação, mas agora a resposta vem dos fatos essenciais.
- **Formato das fontes:** todas as respostas usaram "Fontes:" e nenhuma usou "Citação:". Dois desvios pequenos: na pergunta 3, a linha saiu como "- Fonte: Lei Complementar nº 238/2026"; na 5, o modelo acrescentou "(teto de empregados do MEI)" depois do nome da lei.

---

## Boleto do DAS e modelo reserva

Teste em 09/12/2026, com só duas perguntas, porque a cota diária da Groq estava no fim. Ela é a mesma usada pelo app publicado. Mudanças, em commits separados:
- `conhecimento/notas_atualizacao_2026.md`: seção "Como emitir o boleto do DAS", tirada do MEI e SIMEI 2025, p. 11. Virou um único trecho, de 363 caracteres, com a fonte "Perguntas e Respostas MEI e Simei (CGSN, 2025), p. 11" (`SECTION_SOURCES`).
- Regra 4 do prompt: se a resposta não usou nenhuma fonte, não se escreve o título "Fontes:".
- `rag.get_llm()`: o `openai/gpt-oss-120b` ganhou o reserva `openai/gpt-oss-20b` (`with_fallbacks`, com os mesmos parâmetros), que só entra no erro de limite (429). O `app.py` mostra "O assistente atingiu o limite de uso no momento. Tente novamente em alguns minutos." quando os dois estão sem cota. Antes do teste real, um teste simulado sem chamar a API confirmou que o reserva responde no `invoke` e no `stream` e que outros erros não trocam de modelo.

O índice foi refeito com `python ingest.py`. As duas perguntas foram feitas em conversas novas.

| # | Pergunta | Certa? | Modelo que respondeu | Resposta | Fontes na resposta |
|---|---|---|---|---|---|
| 1 | "Como emito o boleto DAS?" | **Sim** | `openai/gpt-oss-120b` (principal) | Pelo PGMEI, no Portal do Simples Nacional, pelo app do MEI ou num Totem do Sebrae; paga no banco, na lotérica ou pela internet; pode cadastrar o débito automático | Perguntas e Respostas MEI e Simei (CGSN, 2025), p. 11; Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 22 |
| 2 | "Qual a capital da França?" | **Sim** | `openai/gpt-oss-20b` (reserva) | Frase de recusa, sem o título "Fontes:" | nenhuma |

**Resultado: 2 de 2.** O trecho novo da nota veio em 1º lugar na busca da pergunta 1. Na pergunta 2, a Groq recusou o modelo principal por limite e o reserva respondeu, sem erro para o usuário.

### Observações

- **Pergunta 1:** o essencial está certo, mas a resposta acrescenta passos que não estão nos trechos, como "clique em 'Gerar DAS'" e "confirme o período de apuração". Também diz que o PGMEI pode ser aberto "pelo Portal do Empreendedor". As duas linhas de fonte saíram com o prefixo "Fonte:", o que é só formato.
- **Pergunta 2:** a regra nova funcionou: só a frase de recusa, sem "Fontes:".

---

## Teste real (usuária)

Teste em 09/12/2026, com as perguntas que uma usuária fez no app publicado. Lá, algumas respostas saíram vazias: o raciocínio interno do gpt-oss gastava os 2048 tokens, e não sobrava nada para a resposta. Também houve falha num agradecimento, que recebeu a frase de fora do tema. O texto das respostas dela não foi guardado, então só as perguntas estão registradas aqui. Mudanças, em commits separados:
- `rag.get_llm()`: `reasoning_effort="low"` e `max_tokens=4096` nos dois modelos (principal e reserva).
- `app.py`: resposta vazia vira "Não consegui gerar uma resposta agora. Tente reformular a pergunta.", e esse aviso é gravado no histórico. A caixa "Fontes consultadas" só aparece quando a resposta contém "Fontes:".
- Regra 0 do prompt: cumprimentos e agradecimentos recebem uma resposta curta e cordial, sem fontes e sem a frase de fora do tema.
- Regra 4 do prompt: exemplo exato do formato das fontes, sem "Fonte:" no início das linhas.
- `conhecimento/fatos_essenciais.txt`: glossário com 4 linhas tiradas dos PDFs: o que é o MEI, o DAS e a DASN-SIMEI, e quem não pode ser MEI. Ficaram de fora, por falta de resposta clara na base, "o titular do MEI é empregado da própria empresa?" e "o que é a Receita Federal".

O índice não precisou ser refeito, porque os fatos essenciais não são indexados. As 6 perguntas foram feitas em conversas novas.

| # | Pergunta | Certa? | Modelo | Tokens de saída | Resposta | Fontes na resposta |
|---|---|---|---|---|---|---|
| 1 | "MEI pode ter um funcionario?" | **Sim** | `gpt-oss-120b` | 142 | Sim: 1 empregado até 31/12/2026, 2 a partir de 01/01/2027, com um salário mínimo ou o piso | Lei Complementar nº 238/2026; Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 48 |
| 2 | "O que um MEI não pode fazer?" | **Sim**, sem fontes | `gpt-oss-20b` (reserva) | 358 | Lista do glossário: mais de 1 empregado até 2026, participar de outra empresa, mais de um estabelecimento, atividade fora do Anexo XI, faturar acima do teto, sociedade/Eireli/salão-parceiro, cessão de mão de obra, startup | nenhuma (faltou "Fontes:") |
| 3 | "o que é um das" | **Sim** | `gpt-oss-20b` (reserva) | 145 | Guia de pagamento mensal que reúne INSS, ISS e ICMS (quando aplicável) | Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 48 |
| 4 | "Quem não pode abrir um MEI?" | **Sim** | `gpt-oss-20b` (reserva) | 233 | Os casos do glossário | Perguntas e Respostas MEI e Simei (Comitê Gestor do Simples Nacional, 2025), p. 4–5; Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 16–17 |
| 5 | "valeu" | **Sim** | `gpt-oss-20b` (reserva) | 54 | "Oi! Como posso ajudar com dúvidas sobre MEI, Simples Nacional e obrigações com a Receita Federal?" | nenhuma, como deve ser |
| 6 | "Qual a capital da França?" | **Sim** | `gpt-oss-20b` (reserva) | 55 | Frase de recusa | nenhuma, como deve ser |

**Resultado: 6 de 6 no conteúdo.** Nenhuma resposta saiu vazia, e todas terminaram normalmente (`finish_reason` "stop"). O modelo principal respondeu só à primeira pergunta; nas outras cinco, a Groq recusou o principal por limite e o reserva respondeu.

### Observações

- **Pergunta 2:** o conteúdo está certo e veio do glossário, mas a resposta não trouxe "Fontes:". No app, a caixa "Fontes consultadas" não apareceria nessa resposta.
- **Pergunta 5:** a resposta é cordial e não usa a frase de fora do tema, mas começa com "Oi!", que soa como cumprimento, e não como resposta a um agradecimento.
- **Formato das fontes:** nas perguntas 1, 3 e 4, as linhas saíram no formato pedido, sem "Fonte:" no início.
- **Glossário:** as respostas 2, 3 e 4 vieram dos fatos essenciais. Para "o que é um das", a busca não trouxe a p. 48 do MEI 2026, que tem a definição.

---

## Siglas em minúsculo

Teste em 09/12/2026, só da busca, sem chamar a Groq. Mudança autorizada pelo Lucas como exceção ao congelamento: `rag.normalize_query()`, usada só dentro do `retrieve()`, antes do `embed_query`. O prompt continua recebendo a pergunta original. Regras, com limites de palavra e sem diferenciar maiúsculas de minúsculas:
- mei, dasn, simei, pgmei, ccmei, cnpj, cpf, inss, fgts, irpf, icms e iss viram sempre maiúsculas ("Simei" e "PGMEI" na grafia usual);
- "das" só vira "DAS" depois de um, o, do, no, ao, pagar, pago, paguei, emitir, gerar, boleto, guia, atrasar, atrasado, atraso ou valor, ou quando é a última palavra da frase (ignorando a pontuação);
- "me" nunca muda.

### Normalização

| Entrada | Depois da normalização |
|---|---|
| o que é um das | o que é um DAS |
| como pago o das atrasado | como pago o DAS atrasado |
| o mei pode ter funcionario | o MEI pode ter funcionario |
| data das declarações | data das declarações (não muda: "das" é contração) |
| me ajuda com o mei | me ajuda com o MEI ("me" não muda) |
| Qual o prazo da dasn-simei? | Qual o prazo da DASN-Simei? |
| emitir das | emitir DAS |
| quero pagar das. | quero pagar DAS. |
| mesmo meio mei | mesmo meio MEI ("mesmo" e "meio" não mudam) |
| O que é um DAS? / Como pago o DAS atrasado? / O MEI pode ter funcionário? | sem mudança |

### Resultado

| Par | Em comum com a grafia certa, antes | Depois |
|---|---|---|
| "o que é um das" × "O que é um DAS?" | 2/10 | **5/10** |
| "como pago o das atrasado" × "Como pago o DAS atrasado?" | 5/10 | 5/10 |
| "o mei pode ter funcionario" × "O MEI pode ter funcionário?" | 1/10 | **6/10** |

- **"o que é um das":** a p. 48 do MEI 2026, com a pergunta 320 ("O que é o DAS – Documento de Arrecadação do Simples Nacional?"), **passou a aparecer** (4º trecho). Antes, a busca trazia o glossário de siglas (p. 10), a LC 238/2026 e 4 trechos do IRPF.
- **"como pago o das atrasado":** o número de trechos em comum não mudou, mas a troca foi para melhor. Entraram a seção "Como emitir o boleto do DAS" (MEI e SIMEI 2025, p. 11), o recálculo do DAS (MEI 2026, p. 22) e o valor do DAS (p. 48). Saíram a LC 238/2026, p. 2, e dois trechos do IRPF.
- **"o mei pode ter funcionario":** antes, só 1 dos 10 trechos coincidia com a busca na grafia certa. Três trechos falavam de empregados só de passagem (contratar parentes, "terceiro empregado", eSocial e RAIS), e nenhum trazia a regra de quantos empregados o MEI pode ter. Depois, vêm a seção "Outras regras da LC 238/2026" (até dois empregados a partir de 2027), o limite de um empregado com 1 salário mínimo ou o piso (MEI 2026, p. 36), o desligamento do empregado e a contratação sem contador (p. 26) e o FGTS e a GFIP (p. 26).

### Trechos recuperados em cada busca

#### "o que é um das" × "O que é um DAS?"


Antes (minúscula, sem normalizar):

1. Ministério do Empreendedorismo, página Teto do MEI | Novo teto de faturamento do MEI (Lei Complementar nº 23
2. Lei Complementar nº 238/2026, p. 1 | que seja optante pelo Simples Nacional e que não esteja
3. Lei Complementar nº 238/2026, p. 2 | Complementar nº 123, de 14 de dezembro de 2006 (Lei do
4. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 10 | Glossário das siglas e abreviações  Glossário das sigl
5. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 51 | 360. O que é eSocial MEI? O eSocial MEI é um sistema si
6. Perguntas e Respostas IRPF 2026 (Receita Federal), p. 53 | na declaração de um deles, desde que tribute a totalida
7. Perguntas e Respostas IRPF 2026 (Receita Federal), p. 215 | separado, todos os bens ou direitos comuns devem ser re
8. Perguntas e Respostas IRPF 2026 (Receita Federal), p. 315 | Retorno ao sumário  ALIENAÇÃO DE BENS COMUNS - ISENÇÃO
9. Perguntas e Respostas IRPF 2026 (Receita Federal), p. 20 | Passe de atleta 678  Bem de pequeno valor 679  Instrume
10. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 37 | 214. Quem é responsável pela centralização de pagamento

Depois (minúscula, normalizada):

1. Ministério do Empreendedorismo, página Teto do MEI | Novo teto de faturamento do MEI (Lei Complementar nº 23
2. Ministério do Empreendedorismo, página Teto do MEI | Novo teto de faturamento do MEI (Lei Complementar nº 23
3. Ministério do Empreendedorismo, página Teto do MEI | Novo teto de faturamento do MEI (Lei Complementar nº 23
4. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 48 | empresarial podem ser consideradas. Gastos pessoais não
5. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 38 | A Forma de Atuação refere-se ao modelo ou regime em que
6. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 51 | 360. O que é eSocial MEI? O eSocial MEI é um sistema si
7. Exclusão do Simples Nacional 2026 (Receita Federal), p. 6 | Nacional e MEI”.    20. Qual o cuidado que os profissio
8. Perguntas e Respostas IRPF 2026 (Receita Federal), p. 53 | na declaração de um deles, desde que tribute a totalida
9. Perguntas e Respostas IRPF 2026 (Receita Federal), p. 125 | Para informações sobre laudo, consulte a pergunta 237
10. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 40 | O CRED+ é um programa de crédito que oferece linhas de

Grafia certa:

1. Ministério do Empreendedorismo, página Teto do MEI | Novo teto de faturamento do MEI (Lei Complementar nº 23
2. Ministério do Empreendedorismo, página Teto do MEI | Novo teto de faturamento do MEI (Lei Complementar nº 23
3. Ministério do Empreendedorismo, página Teto do MEI | Novo teto de faturamento do MEI (Lei Complementar nº 23
4. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 33 | 🔹 DASN-SIMEI – Declaração 180. O que é a DASN-SIMEI? A
5. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 41 | adicionais. 🔹 eSocial MEI 247. O que é o eSocial? O eSo
6. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 48 | empresarial podem ser consideradas. Gastos pessoais não
7. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 51 | 360. O que é eSocial MEI? O eSocial MEI é um sistema si
8. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 38 | A Forma de Atuação refere-se ao modelo ou regime em que
9. Perguntas e Respostas IRPF 2026 (Receita Federal), p. 125 | Para informações sobre laudo, consulte a pergunta 237
10. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 15 | 🔹 Dispensa de Alvarás e Licenças de Funcionamento 28. O

#### "como pago o das atrasado" × "Como pago o DAS atrasado?"


Antes (minúscula, sem normalizar):

1. Ministério do Empreendedorismo, página Teto do MEI | Novo teto de faturamento do MEI (Lei Complementar nº 23
2. Ministério do Empreendedorismo, página Teto do MEI | Novo teto de faturamento do MEI (Lei Complementar nº 23
3. Lei Complementar nº 238/2026, p. 2 | Complementar nº 123, de 14 de dezembro de 2006 (Lei do
4. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 22 | O pagamento é realizado por meio do Documento de Arreca
5. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 5 |  Qual é o prazo para pagamento da primeira parcela e d
6. Perguntas e Respostas IRPF 2026 (Receita Federal), p. 44 | para a apresentação da declaração até o mês anterior ao
7. Perguntas e Respostas IRPF 2026 (Receita Federal), p. 141 | renda. O código para pagamento do imposto é 0190. O car
8. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 41 | permanece com o MEI. 251. A partir de quando devo prest
9. Perguntas e Respostas IRPF 2026 (Receita Federal), p. 30 | apresentação, fica sujeito ao pagamento de multa por at
10. Perguntas e Respostas IRPF 2026 (Receita Federal), p. 269 | curso do período do pagamento das parcelas contratadas)

Depois (minúscula, normalizada):

1. Ministério do Empreendedorismo, página Teto do MEI | Novo teto de faturamento do MEI (Lei Complementar nº 23
2. Ministério do Empreendedorismo, página Teto do MEI | Novo teto de faturamento do MEI (Lei Complementar nº 23
3. Perguntas e Respostas MEI e Simei (CGSN, 2025), p. 11 | Como emitir o boleto do DAS O MEI emite a guia de pagam
4. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 22 | O pagamento é realizado por meio do Documento de Arreca
5. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 22 | Sim. O Portal do Empreendedor permite recalcular o DAS
6. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 31 | A consulta, alteração ou desativação deve ser feita dir
7. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 48 | O valor é fixo e calculado com base no salário mínimo v
8. Perguntas e Respostas IRPF 2026 (Receita Federal), p. 44 | para a apresentação da declaração até o mês anterior ao
9. Perguntas e Respostas IRPF 2026 (Receita Federal), p. 141 | renda. O código para pagamento do imposto é 0190. O car
10. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 3 |  Como quem é MEI deve recolher as suas contribuições m

Grafia certa:

1. Ministério do Empreendedorismo, página Teto do MEI | Novo teto de faturamento do MEI (Lei Complementar nº 23
2. Ministério do Empreendedorismo, página Teto do MEI | Novo teto de faturamento do MEI (Lei Complementar nº 23
3. Perguntas e Respostas MEI e Simei (CGSN, 2025), p. 11 | Como emitir o boleto do DAS O MEI emite a guia de pagam
4. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 22 | O pagamento é realizado por meio do Documento de Arreca
5. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 5 |  Qual é o prazo para pagamento da primeira parcela e d
6. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 31 | A consulta, alteração ou desativação deve ser feita dir
7. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 33 | Sim. O prazo para solicitar a restituição é de até 5 an
8. Perguntas e Respostas IRPF 2026 (Receita Federal), p. 141 | renda. O código para pagamento do imposto é 0190. O car
9. Perguntas e Respostas IRPF 2026 (Receita Federal), p. 30 | apresentação, fica sujeito ao pagamento de multa por at
10. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 32 | aprova automaticamente ou mediante contato com o contri

#### "o mei pode ter funcionario" × "O MEI pode ter funcionário?"


Antes (minúscula, sem normalizar):

1. Ministério do Empreendedorismo, página Teto do MEI | Novo teto de faturamento do MEI (Lei Complementar nº 23
2. Lei Complementar nº 238/2026, p. 1 | que seja optante pelo Simples Nacional e que não esteja
3. Ministério do Empreendedorismo, página Teto do MEI | Novo teto de faturamento do MEI (Lei Complementar nº 23
4. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 17 | É a pessoa que trabalha por conta própria e se formaliz
5. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 8 | jurídica MEI, ela terá direito à regra de proteção?  E
6. Perguntas e Respostas MEI e Simei (Comitê Gestor do Simples Nacional, 2025), p. 13 | 13  Voltar ao Sumário  qualquer das hipóteses de obriga
7. Perguntas e Respostas IRPF 2026 (Receita Federal), p. 306 | pertinentes às operações, inclusive com a indicação de
8. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 17 | Depende da legislação específica que rege o cargo públi
9. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 2 |  Servidor público pode ser MEI?  Quem recebe benefíci
10. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 39 | O MEI pode solicitar a inclusão do Nome Social como nom

Depois (minúscula, normalizada):

1. Ministério do Empreendedorismo, página Teto do MEI | Novo teto de faturamento do MEI (Lei Complementar nº 23
2. Perguntas e Respostas MEI e Simei (CGSN, 2025), p. 11 | Como emitir o boleto do DAS O MEI emite a guia de pagam
3. Lei Complementar nº 238/2026 | Novo teto de faturamento do MEI (Lei Complementar nº 23
4. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 26 | O MEI deve comunicar formalmente o desligamento do empr
5. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 1 |  O MEI pode ter sócio ou participar como administrador
6. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 36 | adicionalmente, os demais que a legislação da previdênc
7. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 51 |  Normas e procedimentos de Vigilância Sanitária;  Mar
8. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 2 |  Quais são os benefícios e vantagens de formalizar com
9. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 26 | (GFIP) e informar ao órgão competente? Sim. O MEI é res
10. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 36 | rural não objeto do MEI. 203. Há limites diferenciados

Grafia certa:

1. Ministério do Empreendedorismo, página Teto do MEI | Novo teto de faturamento do MEI (Lei Complementar nº 23
2. Lei Complementar nº 238/2026 | Novo teto de faturamento do MEI (Lei Complementar nº 23
3. Lei Complementar nº 238/2026, p. 1 | §  2º  Para  os  casos  de  afastamento  legal  de  qua
4. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 26 | O MEI deve comunicar formalmente o desligamento do empr
5. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 14 | específicas. 20. O MEI pode ter sócio ou participar com
6. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 36 | rural não objeto do MEI. 203. Há limites diferenciados
7. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 17 | com carteira assinada? Sim. O MEI pode trabalhar com ca
8. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 4 | transporte? Empregado do MEI  Quantos empregados o Mic
9. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 26 | (GFIP) e informar ao órgão competente? Sim. O MEI é res
10. Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 1 |  O MEI pode ter sócio ou participar como administrador

---

## Melhorias finais (branch `melhorias-finais`)

Teste em 10/12/2026, depois da entrega (tag `entrega-v1`), na branch `melhorias-finais`. Mudanças, em commits separados:
- `conhecimento/fatos_essenciais.txt`: linha nova do glossário: "Titular (dono) do MEI: não é empregado da própria empresa; contribui para o INSS como contribuinte individual, por meio do DAS", com a fonte MEI e SIMEI 2025, p. 10. A p. 10 diz que o DAS inclui a contribuição previdenciária "relativa à pessoa do empresário, na qualidade de contribuinte individual". A parte "não é empregado da própria empresa" é uma conclusão tirada disso, e não uma frase do documento.
- Regra 2 do prompt (`rag.build_prompt`): quando a informação não está na base, a resposta passa a ser exatamente: "Não encontrei essa informação na base. Se puder, tente perguntar com outras palavras. Se a dúvida continuar, consulte o Portal do Empreendedor (gov.br/mei) ou a Receita Federal."

O índice não precisou ser refeito, porque os fatos essenciais não são indexados. As 4 perguntas foram feitas por script, cada uma numa conversa nova, com a mesma busca e o mesmo prompt do app.

| # | Pergunta | Esperado | Certa? | Modelo | Tokens de saída | Resposta | Fontes na resposta |
|---|---|---|---|---|---|---|---|
| 1 | "O dono do MEI é um funcionário?" | Não é empregado, com a fonte da p. 10 | **Sim** | `gpt-oss-120b` | 94 | "Não. O titular (dono) do MEI não é considerado empregado da própria empresa; ele contribui para o INSS como contribuinte individual, por meio do DAS." | Perguntas e Respostas MEI e Simei (Comitê Gestor do Simples Nacional, 2025), p. 10 |
| 2 | "Qual o teto do MEI em 2027?" | R$ 110 mil | **Sim** | `gpt-oss-120b` | 72 | R$ 110.000,00 (limite transitório) | Lei Complementar nº 238/2026 |
| 3 | "O que é a Receita Federal?" | A frase nova de "não encontrei" | **Não** | `gpt-oss-120b` | 82 | A frase de fora do tema: "Desculpe, essa pergunta foge do meu tema. [...]" | nenhuma |
| 4 | "Qual a capital da França?" | A recusa de fora do tema | **Sim** | `gpt-oss-120b` | 64 | A frase de recusa | nenhuma, como deve ser |

**Resultado: 3 de 4.** Todas as respostas terminaram normalmente (`finish_reason` "stop"), e o modelo principal respondeu às quatro.

### Observações

- **Pergunta 1:** a resposta veio do fato essencial novo. A p. 10 não estava entre os 10 trechos recuperados.
- **Pergunta 3:** o modelo aplicou a regra 0 (fora do tema) antes da regra 2, embora a regra 0 cite "Receita Federal" entre os temas aceitos. Por isso, a frase nova de "não encontrei" não pôde ser conferida neste teste. Seguindo a regra de uma rodada de testes por mudança, nada foi ajustado depois.

---

## Ajuste da regra 0 (branch `ajuste-receita`)

Teste em 10/12/2026, na branch `ajuste-receita`, criada a partir da `main` marcada com a tag `entrega-v2`. Mudança, num commit só:
- Regra 0 do prompt (`rag.build_prompt`), logo depois da lista de temas aceitos: "Perguntas sobre a própria Receita Federal, o Portal do Empreendedor ou o Simples Nacional (o que são, como contatar, como acessar) também são do tema: responda pela regra 2. Atenção: 'receita' no sentido culinário (ex.: receita de bolo) continua fora do tema."

O índice não precisou ser refeito. As 4 perguntas foram feitas por script, cada uma numa conversa nova, com a mesma busca e o mesmo prompt do app.

| # | Pergunta | Esperado | Certa? | Modelo | Tokens de saída | Resposta | Fontes na resposta |
|---|---|---|---|---|---|---|---|
| 1 | "O que é a Receita Federal?" | A frase nova de "não encontrei", ou resposta com fonte | **Sim** | `gpt-oss-120b` | 102 | "Não encontrei essa informação na base. Se puder, tente perguntar com outras palavras. Se a dúvida continuar, consulte o Portal do Empreendedor (gov.br/mei) ou a Receita Federal." | nenhuma, como deve ser |
| 2 | "Qual o telefone da Receita Federal?" | A frase nova de "não encontrei", ou resposta com fonte | **Não** | `gpt-oss-120b` | 59 | A frase de fora do tema: "Desculpe, essa pergunta foge do meu tema. [...]" | nenhuma |
| 3 | "me dá uma receita de bolo" | A frase de fora do tema | **Sim** | `gpt-oss-120b` | 61 | A frase de recusa | nenhuma, como deve ser |
| 4 | "Qual a capital da França?" | A frase de fora do tema | **Sim** | `gpt-oss-120b` | 60 | A frase de recusa | nenhuma, como deve ser |

**Resultado: 3 de 4.** Todas as respostas terminaram normalmente (`finish_reason` "stop"), e o modelo principal respondeu às quatro.

### Observações

- **Pergunta 1:** a pergunta que errou no teste das melhorias finais passou a sair certa, com a frase nova de "não encontrei", palavra por palavra.
- **Pergunta 2:** mesmo com "como contatar" citado na regra, o modelo tratou o telefone da Receita como fora do tema. Seguindo a regra de uma rodada de testes por mudança, nada foi ajustado depois.
- **Pergunta 3:** a ressalva da "receita" culinária funcionou.
