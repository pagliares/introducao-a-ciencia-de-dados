# Mapa de fontes: ementa × bibliografia

Disciplina **Introdução à Ciência de Dados** (60h, 2027/01), Bacharelado em Ciência de Dados, ICSA/UNIFAL-MG, campus Varginha. Prof. Rodrigo Martins Pagliares.

Este documento cruza cada tópico da ementa com os capítulos da bibliografia básica e complementar do PPC. Serve como apoio ao professor na preparação das aulas.

## Como ler as marcações

| Marca | Significado |
|---|---|
| ✅ | Conferido no sumário publicado pela editora em 20/12/2026. |
| ⚠️ | Inferido: vem do sumário conhecido da obra e não foi conferido na fonte original nesta revisão. Vale checar no exemplar da Minha Biblioteca antes de citar número de capítulo em plano de ensino. |

## Observações sobre as edições

- **Grus.** A referência do PPC traz "2. ed. … 2016", mas a 1ª edição brasileira é de 2016 e a 2ª é de 2021 ⚠️. O ISBN 9788550816463 é o que vale para localizar o e-book. Os títulos de capítulo abaixo seguem a 2ª edição; os títulos em português são tradução aproximada ⚠️.
- **VanderPlas.** A edição brasileira de 2025 corresponde à 2ª edição original (2022/2023), organizada em 50 capítulos em cinco partes ⚠️.
- **Roch.** Sumário conferido no PDF da Cambridge University Press ✅.
- Demais livros: sumários ⚠️.

---

## 1. Mapa por tópico da ementa

> Desde 01/01/2027, a base dos slides das aulas 2 a 20 e 23 a 32 é o livro da disciplina (ver `DECISOES.md`). Nas tabelas 1.1 a 1.5, "base dos slides" descreve a versão anterior, que continua no histórico do repositório.

### 1.1 Evolução da área de Ciência de Dados

| Livro | Onde | Observação |
|---|---|---|
| O'Neil & Schutt ⚠️ | Cap. 1 *Introduction: What Is Data Science?* | Principal referência: Big Data, o "hype", diagrama de Venn de Drew Conway, origem do termo "data scientist" (DJ Patil e Jeff Hammerbacher). Leitura central. |
| Grus ⚠️ | Cap. 1 *Introdução* ("A ascensão dos dados", "O que é ciência de dados?") | Curto e acessível a calouros. |
| VanderPlas ⚠️ | Prefácio, seção *O que é ciência de dados?* | Discute o diagrama de Venn de Conway e a visão interdisciplinar. |
| Zumel & Mount ⚠️ | Cap. 1 *The data science process* | Mais sobre processo do que sobre história. |
| Perkovic ⚠️ | Cap. 1 *Introdução à Ciência da Computação* | Ajuda a situar a computação como uma das disciplinas-mãe da área. |
| Roch ✅ | Cap. 1 *Introduction: A First Data Science Problem* | Matemático demais para o tópico. Só como leitura do professor. |

### 1.2 Noções de atuação do profissional

| Livro | Onde | Observação |
|---|---|---|
| O'Neil & Schutt ✅ | Cap. 2 *Statistical Inference, Exploratory Data Analysis, and the Data Science Process* | Base dos slides das aulas 7 (inferência, população e amostra, N = TODOS), 8 (modelos e análise exploratória) e 9 (processo de ciência de dados, caos, RealDirect), na ordem do livro. |
| O'Neil & Schutt ✅ | Cap. 3 *Algorithms* | Base dos slides da aula 10 (regressão linear, k-vizinhos mais próximos e k-médias de forma intuitiva, sem fórmulas nem código), na ordem do livro, com as figuras 3-1 a 3-9. |
| O'Neil & Schutt ⚠️ | Caps. 4 a 14 (estudos de caso de profissionais convidados) | Bons para leituras curtas que mostram a atuação real, sem exigir a parte técnica. |
| Zumel & Mount ⚠️ | Cap. 1 *The data science process* (papéis no projeto: patrocinador, cliente, cientista de dados, arquiteto de dados, operações; etapas do projeto) | Muito bom para a aula sobre atuação e trabalho em equipe. |
| Zumel & Mount ⚠️ | Caps. 10 *Documentation and deployment* e 11 *Producing effective presentations* | Mostram que comunicar e entregar resultados faz parte do trabalho. |
| Wickham et al. ⚠️ | *Introdução* (ciclo: importar, arrumar, transformar, visualizar, modelar, comunicar) | Figura clássica do ciclo de trabalho, útil em aula. |
| Grus ⚠️ | Cap. 1 (exemplo motivador da DataSciencester) | Mostra, com uma empresa fictícia, perguntas que um cientista de dados responde. |

### 1.3 Aspectos da formação profissional

| Livro | Onde | Observação |
|---|---|---|
| O'Neil & Schutt ⚠️ | Cap. 1 (perfil de competências, "data science profile") | O perfil de competências funciona bem como atividade em sala: cada aluno monta o seu. |
| O'Neil & Schutt ✅ | Cap. 15 *The Students Speak* | Base dos slides da aula 16 (relatos dos estudantes), com as figuras 15-1 a 15-4. Trechos curtos nas aulas 20 (para que usar os dados), 28 (estudos observacionais) e 29 (Kaggle e vazamento de dados), sem repetição. |
| O'Neil & Schutt ✅ | Cap. 16 *Next-Generation Data Scientists, Hubris, and Ethics* | Base dos slides da aula 20 (formação, postura e ética). Trechos curtos nas aulas 28 (correlação e causa), 32 (conselhos de carreira) e 36 (o que é ciência de dados, de novo), sem repetição. |
| Grus ⚠️ | Cap. 26 *Ética de dados* e Cap. 27 *Vá em frente e pratique ciência de dados* | O cap. 27 sugere caminhos de estudo depois do livro. |
| VanderPlas ⚠️ | Prefácio (para quem é o livro, por que Python) | Apoia a discussão sobre por que aprender Python no curso. |
| Perkovic ⚠️ | Cap. 1 | Apoia a discussão sobre pensamento computacional como base da formação. |
| Grus, VanderPlas, Perkovic, Wickham et al., Braun | Capítulos iniciais de programação (ver seção 2) | Nivelamento opcional. A ementa não exige programação, mas uma introdução leve ajuda a mostrar como é a formação. |

### 1.4 Contextos de aplicação de Ciência de Dados

| Livro | Onde | Observação |
|---|---|---|
| O'Neil & Schutt ✅ | Cap. 4 *Spam Filters, Naive Bayes, and Wrangling* | Base dos slides da aula 23 (filtros de spam, dados de texto, limpeza e Naive Bayes por contagens, sem fórmulas), com as figuras 4-1 a 4-3. Trecho na aula 27 (APIs e raspagem da web), sem repetição. |
| O'Neil & Schutt ✅ | Cap. 6 *Time Stamps and Financial Modeling* | Base dos slides da aula 24 (dados com data e hora, séries temporais, finanças e vazamento do futuro, sem fórmulas), com as figuras 6-2 a 6-7, 6-9, 6-10, 6-12 e 6-13. Trechos nas aulas 25 (GetGlue, figura 6-1) e 29 (limite de conferências fora da amostra), sem repetição. |
| O'Neil & Schutt ✅ | Cap. 8 *Recommendation Engines: Building a User-Facing Data Product at Scale* | Base dos slides da aula 25 (gosto parecido, características latentes, grande escala e bolhas de filtro, sem fórmulas), junto do GetGlue, do cap. 6. Trecho na aula 36 (por que estudar álgebra linear), sem repetição. |
| O'Neil & Schutt ✅ | Cap. 9 *Data Visualization and Fraud Detection* | Base da segunda parte dos slides da aula 26 (visualização e arte, detecção de fraudes, precisão e revocação por contagens, sem fórmulas), com as figuras 9-1 a 9-3 e 9-13 a 9-17. Trechos nas aulas 19 (código legível e programação em par), 27 (Tarde, *Cascade*, *Moveable Type* e *Million Dollar Blocks*, figuras 9-5, 9-6 e 9-8), 30 (modelos em produção), 32 (conselhos de Ian Wong) e 36 (o quintal de Tukey), sem repetição. |
| O'Neil & Schutt ✅ | Cap. 11 *Causality* | Base da primeira parte dos slides da aula 28 (correlação e causa, experimentos, testes A/B, paradoxo de Simpson, sem fórmulas), com as figuras 11-1 a 11-5. |
| O'Neil & Schutt ✅ | Cap. 12 *Epidemiology* | Base da segunda parte dos slides da aula 28 (dados médicos, estratificação, estudos que discordam), com a figura 12-1. |
| O'Neil & Schutt ✅ | Cap. 13 *Lessons Learned from Data Competitions: Data Leakage and Model Evaluation* | Base dos slides da aula 29 (competições, vazamento de dados e avaliação de modelos, sem fórmulas), com as figuras 13-1 a 13-4, 13-7 e 13-8. Trecho na aula 31 (como uma cientista-chefe divide o tempo), sem repetição. |
| O'Neil & Schutt ✅ | Cap. 14 *Data Engineering: MapReduce, Pregel, and Hadoop* | Base dos slides da aula 30 (contar palavras em muitos computadores, tolerância a falhas, MapReduce e o papel do engenheiro de dados, sem fórmulas), junto dos modelos em produção, do cap. 9. Trechos nas aulas 20 (privacidade), 25 (o que o modelo mede) e 32 (requisitos de uma vaga), sem repetição. |
| O'Neil & Schutt ⚠️ | Caps. 5, 7 e 10 (redes sociais, jornalismo de dados) | A melhor fonte para este tópico. Cada aula pode trabalhar um contexto. |
| Grus ✅ | Cap. 3 *Visualizing Data* | Base da primeira parte dos slides da aula 26 (gráficos de barras, de linhas e de dispersão, eixos que enganam), na ordem do livro, com as figuras 3-1 a 3-9 e o código do livro. |
| Grus ⚠️ | Caps. 21 *Processamento de linguagem natural*, 22 *Análise de redes*, 23 *Sistemas de recomendação* | Usar só as introduções, como exemplos de aplicação. |
| Zumel & Mount ⚠️ | Exemplos ao longo dos caps. 1 a 3 (crédito, seguro, evasão de clientes) | Exemplos de negócio. |
| VanderPlas ⚠️ | Parte V, cap. 38 *O que é aprendizado de máquina?* e exemplos dos caps. 39 a 50 | Bom para mostrar aplicações de aprendizado de máquina sem entrar na técnica. |
| Roch ✅ | Cap. 5 *Spectral Graph Theory* e Cap. 7 *Random Walks on Graphs and Markov Chains* | Exemplos de aplicação (redes, PageRank), mas com nível matemático alto. Só como leitura do professor. |

### 1.5 Interação com o mercado de trabalho

| Livro | Onde | Observação |
|---|---|---|
| O'Neil & Schutt ⚠️ | Cap. 1 (o que as empresas querem de um cientista de dados) e Cap. 16 | Visão de 2014. Atualizar com dados recentes do mercado brasileiro. |
| Zumel & Mount ⚠️ | Cap. 1 (papéis no projeto) | Ajuda a explicar os cargos (analista, cientista, engenheiro de dados). |
| Grus ⚠️ | Cap. 27 | Sugestões de próximos passos. |
| **Lacuna** | Nenhuma referência da bibliografia trata do mercado brasileiro atual | Complementar com material externo atual (pesquisas sobre o mercado de dados no Brasil, vagas reais, palestras de egressos ou profissionais da região de Varginha). |

---

## 2. Visão por livro

| Livro | Capítulos mais úteis para a ementa | Uso sugerido |
|---|---|---|
| **Zumel & Mount (2014)** ⚠️ | Parte 1, cap. 1 *The data science process*; Parte 3, caps. 10 e 11 | Papéis, etapas do projeto, comunicação de resultados. Caps. 2 a 9 são técnicos em R (fora da ementa). |
| **Grus, 2. ed.** ⚠️ | Cap. 1 *Introdução*; cap. 26 *Ética de dados*; cap. 27 *Vá em frente…* | Abertura da disciplina e fechamento ético. Cap. 2 *Curso relâmpago de Python* é a base dos laboratórios de Python. Cap. 3 *Visualizando dados* é a base da aula 26. Caps. 4 a 25 são técnicos. |
| **VanderPlas (2025)** ⚠️ | Prefácio *O que é ciência de dados?*; Parte I (Jupyter, caps. 1 a 3); cap. 38 | Apresentar o ambiente de trabalho (Jupyter) e o que é aprendizado de máquina, em nível conceitual. NumPy, Pandas, Matplotlib e aprendizado de máquina (caps. 4 a 50) ficam para disciplinas seguintes. |
| **O'Neil & Schutt (2014)** ⚠️ | Caps. 1, 2, 15, 16 e os estudos de caso dos caps. 4 a 14 | **A fonte mais alinhada à ementa.** Base para evolução, atuação, formação, contextos e mercado. |
| **Wickham et al., R4DS 2. ed. (2023)** ⚠️ | *Introdução* (ciclo da ciência de dados) | A figura do ciclo. O restante é técnico em R. |
| **Roch (2025)** ✅ | Cap. 1 | Muito acima do nível. Só leitura do professor. |
| **Perkovic (2016)** ⚠️ | Cap. 1 *Introdução à Ciência da Computação*; caps. 2 a 5 para nivelamento | Situar a computação e oferecer nivelamento em Python. |
| **Braun (2007)** ⚠️ | Cap. 1 *Getting started* | Pouca relação com a ementa. Introdução ao R, se a disciplina mostrar R. |

---

## 3. Sugestão de uso

1. Ter **O'Neil & Schutt** como espinha dorsal das leituras, com **Grus cap. 1** e **Zumel & Mount cap. 1** como textos curtos de apoio, por serem bibliografia básica.
2. Usar os estudos de caso de O'Neil & Schutt para o tópico "contextos de aplicação", uma aula por contexto.
3. Complementar "mercado de trabalho" com fontes brasileiras atuais, que nenhuma das referências cobre.

## Fonte conferida

- Sumário de Roch (Cambridge University Press): <https://assets.cambridge.org/97810095/09404/toc/9781009509404_toc.pdf> ✅
