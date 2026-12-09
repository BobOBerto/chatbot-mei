# CLAUDE.md — Chatbot MEI

Instruções para o Claude Code neste repositório. Leia antes de qualquer tarefa.

## O projeto

Chatbot de atendimento sobre **MEI (Microempreendedor Individual)** e **Receita Federal**, feito para o Programa de Estágio da FMU. Arquitetura **RAG**: o bot recupera trechos dos documentos oficiais e gera a resposta a partir deles, sem depender só do conhecimento do modelo.

## Quem está programando

Lucas, estudante de Ciência da Computação, **aprendendo a usar o Claude Code neste projeto**. Portanto:

- Converse em **português do Brasil**.
- Trabalhe em passos pequenos e explique em poucas linhas o que vai fazer e por quê, antes de fazer.
- Antes de decisões de arquitetura ou de instalar dependências novas, apresente as opções e espere a escolha dele.
- Quando um comando ou conceito for novo (venv, commit, embeddings etc.), explique numa frase.

## Base de conhecimento

Os PDFs ficam **fora do repositório**, na pasta irmã `../MEI-Receita Federal/`:

- `MEI - 2026 - Perguntas e Responsáveis.pdf`
- `MEI e SIMEI - 2025 - Perguntas e Responsáveis.pdf`
- `DIRF - 2025 - Perguntas e Respostas.pdf`
- `DIRF - 2024 - Perguntas e Respostas.pdf` (atenção: o conteúdo é o P&R do **IRPF 2024**, e não DIRF)

Além dos PDFs, `conhecimento/*.md` (dentro do repositório) traz notas de atualização curadas, que também são indexadas.

### Estrutura do código

- `rag.py`: configuração (caminhos, modelos), embeddings, banco vetorial, LLM e prompt
- `ingest.py`: lê os PDFs e as notas, divide em trechos e salva o Chroma em `chroma_db/`. Rodar de novo sempre que os documentos mudarem.
- `app.py`: interface Streamlit (chat, streaming, fontes, perguntas sugeridas)
- Embeddings: `paraphrase-multilingual-MiniLM-L12-v2` (multilíngue). LLM: `openai/gpt-oss-120b` na Groq.

Regras:

- **Não copie os PDFs para dentro do repositório** nem os versione. O caminho da pasta vem de uma variável no `.env` (`DOCS_DIR`).
- Guarde em cada trecho indexado: nome do arquivo, ano e número da página.
- Quando documentos de anos diferentes discordarem, **prevalece o mais recente**, e a resposta deve dizer o ano da fonte.

### Situação dos documentos (verificada em 08/12/2026)

- **MEI e SIMEI 2025:** é o "Perguntão" oficial do Comitê Gestor do Simples Nacional, atualizado em 29/04/2025. Continua sendo a versão publicada, mas é **anterior à LC 238/2026**.
- **MEI 2026:** não é um PDF oficial. É uma compilação adaptada das Perguntas Frequentes do Portal do Empreendedor (gov.br), datada de 12/02/2026. Também é anterior à LC 238/2026.
- **DIRF 2024 e 2025:** a DIRF foi **extinta**. A última entrega foi em fevereiro de 2025 (ano-calendário 2024). A partir do ano-calendário 2025, as informações vão pelo **eSocial e pela EFD-Reinf**. O bot deve deixar isso claro sempre que alguém perguntar sobre DIRF, e tratar esses PDFs como conteúdo histórico.
- **Mudanças que nenhum PDF da base cobre ainda:**
  - **LC 238/2026** (publicada em 21/10/2026): teto do MEI de R$ 81 mil até 2026, R$ 110 mil em 2027 e R$ 140 mil a partir de 2028 (condicionado à previsão orçamentária); até dois empregados; remissão de dívidas federais do MEI.
  - **Reforma tributária (LC 214/2025):** IBS/CBS na estrutura do MEI a partir de 2027 e criação do nanoempreendedor.
- As fontes complementares (legislação, páginas do gov.br) estão listadas em `FONTES.md`.

## Projeto de referência

`../Trabalho Garantido/` contém um chatbot anterior usado como inspiração (apresentação, estrutura, preparação de ambiente). Atenção: ali o `app.py` é na verdade um **PDF com o código em imagem**, e não um arquivo Python. Use-o como referência de estrutura, sem tentar executá-lo.

## Stack (a mesma do projeto de referência)

- **Interface:** Streamlit (chat com `st.chat_message` / `st.chat_input`)
- **Orquestração:** LangChain (`langchain-community`, `langchain-text-splitters`)
- **Vetores:** Chroma (`langchain-chroma`), persistido em `chroma_db/` (já ignorado pelo Git)
- **LLM:** Groq (`langchain-groq`)
- **Embeddings:** HuggingFace / sentence-transformers (`langchain-huggingface`), de preferência um modelo **multilíngue**, porque os documentos estão em português
- **Leitura de PDF:** pypdf
- **Config:** python-dotenv

Mantenha a arquitetura simples: uma cadeia RAG direta (recuperar → montar o prompt → gerar). **Não introduza agentes, LangGraph ou Deep Agents** sem o Lucas pedir. Antes de usar uma API do LangChain, confira a versão instalada, porque a biblioteca muda depressa.

## Comportamento do chatbot

- Responde **em português**, em linguagem simples, para um microempreendedor leigo.
- Responde **apenas com base nos trechos recuperados**. Se a resposta não estiver nos documentos, diz que não encontrou e sugere o canal oficial (Portal do Empreendedor / Receita Federal).
- **Cita as fontes**: documento, ano e página.
- Não se apresenta como contador nem como consultor jurídico. Em casos específicos, orienta a procurar um contador ou a Receita.

## Segredos — regra inviolável

- A chave da Groq fica **somente** no `.env` (`GROQ_API_KEY=...`). Nunca no código, nunca em commit, nunca impressa no terminal.
- Mantenha um `.env.example` versionado, com os nomes das variáveis e valores vazios.
- Antes de cada commit, confira com `git status` que nenhum `.env` está entrando.

## Ambiente (Windows) — conforme as instruções da professora

- Editor: VS Code, com a pasta do projeto aberta. Terminal integrado: PowerShell. Os caminhos têm espaços e acentos (`Programa de Estágio - FMU`): **sempre entre aspas**.
- Criar o ambiente virtual: `python -m venv venv`
- Ativar: `.\venv\Scripts\Activate.ps1` (deve aparecer `(venv)` no início da linha)
- Se a ativação for bloqueada: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
- Instalar dependências: `python -m pip install -r requirements.txt`
- Executar: `python -m streamlit run app.py`
- O `requirements.txt` segue a lista da professora. Só acrescente pacotes com a concordância do Lucas.

## Git

- Branch principal: `main`. O remoto será um repositório **privado** no GitHub.
- Commits pequenos, com mensagens em português que dizem o que mudou (ex.: `Adiciona leitura dos PDFs da Receita`).
- Nunca faça `push` sem o Lucas pedir.

## Código

- Nomes de variáveis e funções em inglês; comentários, mensagens de interface e textos do bot em português.
- Separe as responsabilidades em módulos: ingestão/indexação dos PDFs, recuperação, prompt/geração, interface.
- A indexação deve poder ser rodada separadamente (ex.: `python ingest.py`), sem reindexar tudo a cada abertura do app.

## Skills úteis, se estiverem instaladas

- `rag-implementation`: estratégias de chunking, recuperação, reranking e avaliação.
- `langchain-build-agent`: padrões atuais do LangChain. Aqui vale a orientação dela de usar uma chamada direta ao modelo quando não há necessidade de agente.
