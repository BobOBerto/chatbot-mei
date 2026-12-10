# Chatbot MEI

Chatbot que responde dúvidas sobre o **MEI (Microempreendedor Individual)** e sobre obrigações com a **Receita Federal**, feito para o Programa de Estágio da FMU.

É pensado para o microempreendedor leigo: responde em português simples, sempre a partir de documentos oficiais, e diz de qual documento, ano e página tirou a informação. Não substitui um contador.

App publicado: https://chatbot-mei-fmu.streamlit.app

## Como funciona (RAG)

O bot usa **RAG** (*Retrieval-Augmented Generation*, geração aumentada por recuperação). Em vez de responder só com o que o modelo de linguagem "sabe", ele faz três passos:

1. **Recupera** os 10 trechos dos documentos mais parecidos com a pergunta.
2. **Monta o prompt** com esses trechos e com as regras de comportamento: responder só com base neles, citar as fontes e recusar perguntas fora do tema.
3. **Gera** a resposta com o modelo de linguagem.

A busca tem **vagas reservadas**, para que nenhum documento tome todas as vagas:

- 3 vagas para as **notas de atualização** e a LC 238/2026, para que as regras novas (por exemplo, o teto de 2027) não fiquem escondidas atrás dos PDFs antigos;
- 2 vagas para os **PDFs do MEI**, para que o P&R do IRPF, que é muito maior, não ocupe tudo;
- 5 vagas para a **busca geral**, em toda a base.

As buscas do MEI e a geral usam MMR (*Maximal Marginal Relevance*), que evita trazer vários trechos repetindo o mesmo assunto.

Antes da busca, `normalize_query()` escreve as siglas em maiúsculas, como aparecem nos documentos ("mei" → "MEI", "das" → "DAS" só quando é a sigla). O prompt continua recebendo a pergunta original.

Além dos trechos, todo prompt leva os **fatos essenciais** de `conhecimento/fatos_essenciais.txt`: o teto do MEI ano a ano, o número de empregados e a extinção da DIRF, cada um com a sua fonte. Eles entram sempre, independentemente da busca, e prevalecem sobre os trechos. O motivo: a pergunta curta "Qual o teto do MEI em 2027?" não recuperava o trecho certo, e o bot respondia que não tinha encontrado a informação. O arquivo é `.txt` de propósito, para não ser indexado.

## Tecnologias

| Parte | Ferramenta |
|---|---|
| Interface | Streamlit |
| Orquestração | LangChain (`langchain-community`, `langchain-text-splitters`) |
| Banco vetorial | Chroma (`langchain-chroma`) |
| Embeddings | FastEmbed, modelo multilíngue `paraphrase-multilingual-MiniLM-L12-v2` (roda em ONNX, sem PyTorch) |
| Modelo de linguagem | `openai/gpt-oss-120b`, na Groq (`langchain-groq`) |
| Leitura de PDF | pypdf |
| Configuração | python-dotenv |

## Estrutura de pastas

```
chatbot-MEI/
├── app.py              # interface Streamlit: chat, respostas em streaming, fontes, perguntas sugeridas
├── rag.py              # configuração, embeddings, banco vetorial, busca, modelo e prompt
├── ingest.py           # lê os PDFs e as notas, divide em trechos e grava o índice
├── requirements.txt    # dependências
├── .env.example        # modelo do arquivo .env (sem valores)
├── base/               # PDFs oficiais indexados
├── conhecimento/       # notas de atualização curadas (.md), também indexadas
├── FONTES.md           # origem e situação de cada documento
└── TESTES.md           # rodadas de testes e resultados
```

## Como rodar localmente (Windows, PowerShell)

1. Crie e ative o ambiente virtual:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   Se a ativação for bloqueada, rode antes `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`.

2. Instale as dependências:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Crie o `.env` a partir do modelo e preencha a sua chave da Groq (`GROQ_API_KEY`):

   ```powershell
   Copy-Item .env.example .env
   ```

   O `.env` é ignorado pelo Git e nunca deve ir para o repositório. O banco vetorial (`CHROMA_DIR`) precisa ficar num caminho **sem acentos**, porque o Chroma não consegue reabrir um índice num caminho com acento. Por isso, no Windows, o padrão é `C:/chroma/chatbot-mei`.

4. Crie o índice (leva alguns minutos):

   ```powershell
   python ingest.py
   ```

5. Abra o app:

   ```powershell
   python -m streamlit run app.py
   ```

Se o índice não existir, o próprio `app.py` cria o índice na primeira vez.

## Base de conhecimento

Documentos indexados (pasta `base/`):

- MEI e SIMEI 2025: Perguntas e Respostas (Comitê Gestor do Simples Nacional)
- MEI 2026: Perguntas e Respostas (compilação das perguntas frequentes do Portal do Empreendedor)
- Lei Complementar nº 238/2026 (novo teto do MEI, até dois empregados, remissão de dívidas)
- Exclusão do Simples Nacional 2026: Perguntas e Respostas (Receita Federal)
- FAQ do Sebrae sobre a Reforma Tributária
- IRPF 2026: Perguntas e Respostas (Receita Federal)

Além dos PDFs, `conhecimento/notas_atualizacao_2026.md` traz notas curadas sobre o que os PDFs ainda não cobrem: o novo teto do MEI, a extinção da DIRF, a reforma tributária e outras. Quando documentos de anos diferentes discordam, prevalece o mais recente.

A origem, a data e a situação de cada documento estão em [FONTES.md](FONTES.md).

## Como atualizar a base

1. Ponha o novo PDF em `base/` ou edite os arquivos `.md` de `conhecimento/`.
2. Pare o app.
3. Rode de novo `python ingest.py`, que apaga e recria o índice.
4. Abra o app outra vez.

Cada trecho indexado guarda o nome do arquivo, o ano (tirado do nome do arquivo) e o número da página. Por isso, ponha o ano no nome do PDF, como os que já estão na pasta.

Também:

- **Fatos críticos** (valores e datas que o bot não pode errar): edite `conhecimento/fatos_essenciais.txt`, um fato por linha, com a fonte. Esse arquivo não é indexado, então não precisa rodar o `ingest.py`.
- **Mudanças no que o `ingest.py` grava** (metadados, divisão em trechos): aumente a constante `INDEX_VERSION` em `rag.py`. Assim o app sabe que o índice antigo não serve mais, mesmo que os arquivos da base não tenham mudado.
- **App publicado:** depois de mudar a base e fazer o push, use **Reboot app** no painel do Streamlit Community Cloud. O app recria o índice no primeiro acesso.

## Resultados dos testes

Na **rodada de entrega**, o bot acertou **10 de 10 perguntas** (8 sobre o tema e 2 fora dele, que ele recusou corretamente). Uma pergunta extra de IRPF saiu parcialmente certa. As perguntas, as respostas e todas as rodadas anteriores estão em [TESTES.md](TESTES.md).

No teste **Fatos essenciais e fontes legíveis**, feito depois, o bot acertou **7 de 7**: o teto de 2027 em três formulações ("Qual o teto do MEI em 2027?", "Teto MEI 2027" e a formulação longa), o teto de 2028 como continuação da conversa, a contratação de funcionário, a DIRF e uma pergunta fora do tema. Em nenhuma resposta a fonte mostrou o nome de um arquivo interno.

No **teste real com uma usuária**, no app publicado, apareceram quatro falhas: respostas vazias (o raciocínio interno do modelo gastava todos os tokens), "não encontrei" em perguntas básicas como "o que é um das", um agradecimento recusado como fora do tema e siglas em minúsculo ("mei", "das") que afastavam a busca do trecho certo. As correções foram o raciocínio "low" no modelo, um glossário curto nos fatos essenciais, uma regra de cordialidade para cumprimentos e agradecimentos e a função `normalize_query()` antes da busca. Resultado: **6 de 6** nas perguntas dela, e a busca em minúsculo ficou bem mais próxima da busca na grafia certa: de 2 para 5 trechos em comum (de 10) em "o que é um das" e de 1 para 6 em "o mei pode ter funcionario".

**O que se aprendeu:** os erros vinham mais da **busca** do que do modelo. O modelo de embeddings lê só os primeiros **128 tokens** de cada trecho (uns 500 caracteres). Com trechos de 1000 caracteres, 43% do texto dos PDFs ficava invisível para a busca. Com trechos de 400 caracteres, nada fica de fora. Além disso, o P&R do IRPF tem **83% dos trechos** da base e tomava as vagas das perguntas sobre o MEI. As vagas reservadas para as notas de atualização e para os PDFs do MEI resolveram isso. Também se aprendeu a mudar uma coisa por vez e a medir cada mudança com a mesma bateria de perguntas, porque um ajuste que corrige uma pergunta pode piorar outra.

## Limitações conhecidas

- **Volta ao Simei depois da exclusão:** ao responder sobre DAS atrasado e exclusão do Simples Nacional, o bot às vezes diz que a nova opção é feita em setembro. Para o MEI, o mês é **janeiro**; setembro é o mês da opção pelo Simples Nacional.
- **MEI e Imposto de Renda:** a regra sai certa (ser MEI, por si só, não obriga nem dispensa a declaração), mas o bot às vezes acrescenta detalhes que não estão nos documentos.
- **Fonte não oficial:** "Perguntas e Respostas sobre o MEI (2026)" é uma compilação não oficial, feita a partir das perguntas frequentes do Portal do Empreendedor. Os números dela devem ser conferidos na fonte oficial. Por exemplo, o percentual de INSS patronal que ela cita para a contratação de empregado (3,5%) deve ser conferido no Portal do Empreendedor.
- **Primeiro acesso demorado:** quando o app publicado acorda ou não encontra o índice, ele baixa o modelo de embeddings e indexa toda a base antes da primeira resposta. Isso pode levar alguns minutos.
- **Perguntas sem acento:** palavras sem acento, como "funcionario", também afastam a busca do trecho certo, e a normalização só corrige as siglas.
- **App dormindo:** no plano gratuito do Streamlit Community Cloud, o app dorme depois de algumas horas sem uso. Quem entra nesse momento vê uma tela com um botão para acordá-lo, e depois espera de 3 a 5 minutos de preparação.
- **Limites da Groq gratuita:** o plano gratuito tem um limite por minuto (8 mil tokens) e uma **cota diária** (200 mil tokens por modelo). Como cada pergunta usa uns 3 mil tokens, a cota rende **cerca de 70 perguntas por dia por modelo**, somando os testes e o app publicado, que usam a mesma chave. Quando o modelo principal (`openai/gpt-oss-120b`) chega ao limite, o app passa a pergunta para um **modelo reserva**, o `openai/gpt-oss-20b`, que tem a sua própria cota. O reserva é menor, e as respostas podem sair um pouco menos cuidadosas. Se os dois estiverem sem cota, o app mostra "O assistente atingiu o limite de uso no momento. Tente novamente em alguns minutos."
- **Não substitui um contador:** o bot dá orientação geral a partir dos documentos oficiais. Para casos específicos, procure um contador, o Portal do Empreendedor (gov.br/mei) ou a Receita Federal.
