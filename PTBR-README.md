

# ChatBot Agro Multimodal

Sistema de conversação baseado em LLM com suporte a RAG (Retrieval-Augmented Generation), persistência de memória, pesquisa web, processamento de documentos, transcrição de áudio e análise de imagens.

## Visão Geral

O sistema é composto por quatro camadas principais:

1. Interface Web (Frontend)
2. Orquestração do agente (LangGraph)
3. Serviços de IA (Groq)
4. Persistência e recuperação de conhecimento (MongoDB + ChromaDB)

A aplicação permite que usuários interajam por texto, áudio, imagens e documentos. O conteúdo enviado pode ser incorporado à base vetorial para posterior recuperação contextual durante as conversas.

---

## Arquitetura

```text
Frontend (HTML/CSS/JS)
          │
          ▼
      Streamlit
          │
          ▼
      LangGraph
          │
 ┌────────┼────────┐
 ▼        ▼        ▼
LLM     Ferramentas  Memória
Groq     Externas    Vetorial
```

### Fluxo de Conversação

```text
Usuário
   │
   ▼
Frontend
   │
   ▼
LangGraph
   │
   ├── Recuperação de memória
   ├── Consulta vetorial (RAG)
   ├── Pesquisa web
   └── Chamada ao LLM
            │
            ▼
       Resposta
```

---

## Tecnologias Utilizadas

### Orquestração

#### LangGraph

Responsável pela definição do fluxo de execução do agente:

* Recuperação de memória
* Execução de ferramentas
* Controle de estado da conversa
* Encaminhamento para o modelo principal

#### LangChain

Utilizado como camada de integração entre:

* Modelos de linguagem
* Ferramentas
* Banco vetorial
* Prompts

---

## Modelos de IA

### Modelo Principal

```text
llama-3.3-70b-versatile
```

Responsável por:

* Conversação
* Raciocínio
* Uso de ferramentas
* Síntese de contexto

### Modelo Auxiliar

```text
llama-3.1-8b-instant
```

Responsável por:

* Extração de informações
* Resumo de documentos
* Processamento auxiliar

### Modelo de Visão

```text
llama-3.2-90b-vision-preview
```

Responsável por:

* Análise de imagens
* OCR
* Interpretação de capturas de tela
* Descrição visual

### Modelo de Transcrição

```text
whisper-large-v3
```

Responsável por:

* Conversão de áudio para texto
* Processamento de mensagens de voz

---

## Persistência de Dados

### MongoDB

Armazena dados estruturados:

* Conversas
* Configurações do usuário
* Metadados de arquivos
* Preferências de interface

### ChromaDB

Armazena embeddings para:

* Documentos enviados
* Memórias de longo prazo
* Fragmentos recuperáveis via RAG

Modelo de embeddings:

```text
sentence-transformers/all-MiniLM-L6-v2
```

---

## Sistema de Memória

A memória é dividida em duas categorias.

### Memória Conversacional

Mantida no MongoDB.

Utilizada para:

* Histórico da sessão
* Continuidade da conversa

### Memória Semântica

Mantida no ChromaDB.

Utilizada para:

* Recuperação por similaridade
* Informações persistentes sobre o usuário
* Conhecimento extraído de documentos

Exemplo:

```text
Usuário: "Meu nome é João."
```

A informação é armazenada como memória semântica.

Posteriormente:

```text
Usuário: "Qual é meu nome?"
```

O sistema consulta o banco vetorial e recupera a informação armazenada.

---

## Processamento de Arquivos

Arquivos suportados:

* PDF
* DOCX
* TXT

Fluxo:

```text
Upload
   │
   ▼
Extração de texto
   │
   ▼
Chunking
   │
   ▼
Embeddings
   │
   ▼
ChromaDB
```

O conteúdo indexado passa a fazer parte da base de conhecimento consultável pelo agente.

---

## Processamento de Imagens

Fluxo:

```text
Imagem
   │
   ▼
Llama 4 Scout
   │
   ▼
Descrição/OCR
   │
   ▼
Contexto do agente
```

A descrição produzida pelo modelo é utilizada como contexto adicional durante a geração da resposta.

---

## Processamento de Áudio

Fluxo:

```text
Áudio
   │
   ▼
Whisper
   │
   ▼
Texto transcrito
   │
   ▼
LLM principal
```

O frontend preserva o arquivo original para reprodução pelo usuário enquanto o backend trabalha apenas com a transcrição.

---

## Pesquisa Web

Ferramenta utilizada:

```text
DuckDuckGo Search
```

Empregada quando o agente identifica necessidade de informações externas ou atualizadas.

Exemplos:

* Previsão do tempo
* Notícias agrícolas
* Cotações de commodities
* Eventos recentes

---

## Frontend

A interface foi implementada como um componente customizado integrado ao Streamlit.

Tecnologias:

* HTML
* CSS
* JavaScript
* WebRTC

Funcionalidades:

* Conversas persistentes
* Upload de arquivos
* Captura de imagem via câmera
* Gravação de áudio
* Seleção de avatares
* Temas personalizados

---

## Containerização

Toda a aplicação é executada através de Docker Compose.

Serviços:

```text
app
mongodb
```

Inicialização:

```bash
docker compose up --build
```

---

## Estrutura Geral

```text
src/
├── frontend/
│   └── index.html       (Interface visual HTML/CSS/JS nativa customizada)
├── memory.py            (Lógica de histórico e banco MongoDB)
├── rag.py               (Extração, banco vetorial ChromaDB e inferência multimodal)
├── tools.py             (Declaração das ferramentas acopladas ao agente)
├── graph.py             (Grafo de raciocínio, roteamento e regras de negócio)
├── llm.py               (Instanciação do modelo Groq e suas configurações)
└── app.py               (Servidor Streamlit e orquestração backend-frontend)

chroma_db/               (Armazenamento local do Banco Vetorial/Embeddings)
public/
└── uploads/             (Arquivos enviados pelo usuário salvos em disco)

mongodb/                 (Volume Docker com dados persistentes das conversas)
```

---

## Objetivo do Projeto

Fornecer uma plataforma conversacional multimodal capaz de combinar:

* Conversação baseada em LLM
* Recuperação de conhecimento via RAG
* Memória persistente
* Pesquisa web
* Processamento de documentos
* Processamento de imagens
* Processamento de áudio

em uma única aplicação integrada.

## Limitações e Restrições Conhecidas

Este projeto foi desenvolvido com fins acadêmicos e de aprendizado. Seu objetivo principal é servir como ambiente de experimentação para integração de LLMs, RAG, bancos vetoriais, persistência de memória e interfaces multimodais.

### Natureza do Projeto

* Este não é um produto comercial.
* Este sistema não foi projetado para uso em produção.
* Não há garantias de estabilidade, disponibilidade ou suporte contínuo.
* O projeto foi desenvolvido como atividade de estudo e exploração tecnológica.

### Pesquisa na Web

Embora o agente possua capacidade de realizar pesquisas na internet, existem limitações importantes:

* Não realiza pesquisa profunda ou investigação extensiva em múltiplas fontes.
* Não executa processos avançados de validação cruzada de informações.
* Não garante a veracidade, atualidade ou confiabilidade das informações encontradas.
* Pode retornar conteúdo desatualizado, incompleto ou proveniente de fontes de baixa qualidade.

As respostas geradas a partir de pesquisas externas devem sempre ser verificadas por fontes independentes.

### Processamento de Imagens

O sistema possui arquitetura preparada para análise de imagens, OCR e interpretação visual.

Entretanto, no estado atual do projeto, o modelo de visão utilizado encontra-se indisponível ou descontinuado pelo provedor de inferência utilizado.

Como consequência:

* O processamento de imagens pode não funcionar.
* Solicitações envolvendo análise visual podem falhar.
* Recursos multimodais relacionados à visão computacional podem permanecer temporariamente desativados até a integração de um novo modelo compatível.

### Persistência de Memória e RAG

O sistema utiliza MongoDB e ChromaDB para armazenamento de conversas e recuperação semântica de informações.

No entanto:

* Não existe garantia de que toda interação será armazenada.
* Nem todo conteúdo enviado pelo usuário será convertido em embeddings.
* Nem toda informação poderá ser recuperada posteriormente.
* Algumas informações podem deixar de ser indexadas devido a limitações da pipeline de processamento.

Embora a maior parte das interações relevantes seja armazenada, a persistência não deve ser considerada completa ou determinística.

### Qualidade do Código e Arquitetura

O projeto foi construído com foco em aprendizado e experimentação.

Por esse motivo:

* Não segue integralmente padrões de arquitetura consolidados para sistemas corporativos.
* Algumas decisões técnicas priorizam simplicidade e velocidade de desenvolvimento em detrimento de manutenibilidade.
* Existem trechos de código que podem exigir refatoração futura.
* A estrutura atual pode dificultar manutenção, expansão e testes automatizados.

O código deve ser interpretado como um protótipo funcional e não como uma referência de engenharia de software para ambientes de produção.