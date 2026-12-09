# Fontes da base de conhecimento

Levantamento feito em 08/12/2026. Os arquivos baixados ficam na pasta `../MEI-Receita Federal/`, fora do repositório.

## Base atual

| Arquivo | Origem | Data | Situação |
|---|---|---|---|
| MEI e SIMEI - 2025 | Perguntão oficial do Comitê Gestor do Simples Nacional | 29/04/2025 | É a versão vigente publicada, mas é anterior à LC 238/2026 |
| MEI - 2026 | Compilação adaptada das Perguntas Frequentes do Portal do Empreendedor | 12/02/2026 | Não é documento oficial; anterior à LC 238/2026 |
| DIRF - 2025 | Receita Federal, PGD DIRF 2025 (ano-calendário 2024) | 30/12/2024 | Histórico: foi a última DIRF |
| DIRF - 2024 | **Na verdade é o Perguntas e Respostas do IRPF 2024** (Imposto de Renda Pessoa Física, ano-calendário 2023), e não DIRF | 03/05/2024 | Desatualizado: substituir pelo P&R IRPF 2026 (v1.0, 22/04/2026, ano-calendário 2025) e renomear o arquivo |
| notas_atualizacao_2026.md | Notas curadas (pasta `conhecimento/` do repositório) | 08/12/2026 | Cobre LC 238/2026, extinção da DIRF, reforma tributária |

## Fontes complementares sugeridas

### Oficiais: prioridade alta

1. **Perguntas e Respostas MEI e Simei** (versão online, para conferir se há atualização):
   https://www8.receita.fazenda.gov.br/SimplesNacional/Arquivos/manual/PerguntaoMEI.pdf
2. **Perguntas Frequentes do Portal do Empreendedor** (fonte original do arquivo "MEI - 2026"; convém salvar de novo a versão atual):
   https://www.gov.br/empresas-e-negocios/pt-br/empreendedor/perguntas-frequentes
3. **Teto do MEI, página do Ministério do Empreendedorismo** (perguntas e respostas sobre a LC 238/2026):
   https://www.gov.br/memp/pt-br/teto-do-mei
4. **Lei Complementar nº 238/2026**: texto integral no Planalto (planalto.gov.br → Legislação → Leis Complementares).
5. **Lei Complementar nº 123/2006** (Lei do Simples Nacional, base legal do MEI):
   https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp123.htm
6. **Exclusão do Simples Nacional 2026, Perguntas e Respostas** (MEI com débitos):
   https://www.gov.br/receitafederal/pt-br/assuntos/noticias/2026/marco/receita-federal-emite-termo-de-exclusao-para-devedores-do-simples-nacional-incluindo-mei/perguntas-e-respostas-contribuinte-2026.pdf
7. **Perguntas e Respostas do Simples Nacional** (em atualização para a reforma tributária):
   https://www8.receita.fazenda.gov.br/SimplesNacional/Arquivos/manual/perguntaosn.pdf

### Reforma tributária: prioridade média

8. **Lei Complementar nº 214/2025** (IBS/CBS, nanoempreendedor, Anexo VII da LC 123):
   https://www.in.gov.br/en/web/dou/-/lei-complementar-n-214-de-16-de-janeiro-de-2025-607430757
9. **E-book do Sebrae "Reforma Tributária: Pequenos Negócios"** (linguagem acessível):
   https://sebrae.com.br/Sebrae/Portal%20Sebrae/Reforma%20tributaria/CTDs/Reforma_Tribut%C3%A1ria_Pequenos_Neg%C3%B3cios_-_ebook.pdf

### Imposto de Renda

- **Perguntas e Respostas IRPF 2026** (Receita Federal, 745 perguntas, ano-calendário 2025). Substitui o arquivo de 2024. Fica em gov.br/receitafederal → Meu Imposto de Renda.

### Como baixar páginas da web como PDF

Use **"Salvar como PDF"** no Chrome ou no Edge. **Não use "Microsoft Print to PDF"**: ele transforma o texto em imagem, e o chatbot não consegue ler. Foi o que aconteceu com o edital do Trabalho Garantido. O `ingest.py` avisa quando um PDF não tem texto.

### Substituição da DIRF

10. Instrução Normativa RFB nº 2.181/2024 e as páginas da Receita sobre **EFD-Reinf** e **eSocial**. Servem para o bot explicar o que substituiu a DIRF.

## Critérios para incluir uma fonte

- Preferir órgãos oficiais (Receita Federal, CGSN, gov.br, Planalto) e o Sebrae.
- Sites de contabilidade e notícias servem só para entender um tema. Não entram na base.
- Registrar data e origem de cada arquivo, para o bot citar o ano da informação.
