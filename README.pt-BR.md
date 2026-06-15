# Dashboard Estratégico de ESG & E-Waste 🌍♻️

### Inteligência Executiva | Arquitetura Medalhão

[🇺🇸 English](README.md) • [🇧🇷 Português](README.pt-BR.md)

---

> ⚠️ **Aviso Importante**
>
> Este projeto foi desenvolvido exclusivamente para fins educacionais e de portfólio. Todos os conjuntos de dados, métricas, premissas logísticas e relatórios gerados são fictícios e não devem ser interpretados como relatórios corporativos utilizados em ambientes de produção.

---

<p align="center">
  <img src="docs/images/banner_pt.png" alt="Banner do Dashboard ESG & E-Waste" width="100%">
</p>

---

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)
![DuckDB](https://img.shields.io/badge/DuckDB-Analytics-yellow)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Engineering-lightgrey)
![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Charts-purple)
![Pydeck](https://img.shields.io/badge/Pydeck-Geospatial-green)
![ESG](https://img.shields.io/badge/ESG-Analytics-success)

---

# 📖 Sobre o Projeto

Este projeto foi desenvolvido para conectar duas áreas cada vez mais relevantes nas organizações modernas:

* Engenharia de Dados
* ESG (Environmental, Social and Governance)

O cenário de negócio escolhido é a logística reversa de resíduos eletrônicos (*E-Waste*). À medida que o volume de equipamentos eletrônicos descartados cresce em todo o mundo, as organizações enfrentam desafios cada vez maiores relacionados a custos de transporte, conformidade com metas de reciclagem, impacto ambiental e governança operacional.

A solução simula um fluxo analítico completo, desde a geração e validação dos dados até dashboards executivos e relatórios automatizados, permitindo explorar indicadores ESG e eficiência logística por meio de uma experiência interativa.

---

# 🏗️ Arquitetura

O projeto segue uma **Arquitetura Medalhão simplificada**, priorizando modularidade, facilidade de manutenção e separação de responsabilidades.

```mermaid
flowchart LR

subgraph DG["📦 Geração de Dados"]
    A["⚙️ generate_data.py<br/>Dataset Sintético de E-Waste"]
end

subgraph RAW["🥉 Camada Raw"]
    B["📄 Arquivos Parquet Brutos"]
end

subgraph DE["⚡ Motor de Dados"]
    C["🔍 Validação de Dados"]
    D["🛡️ Regras de Qualidade"]
    E["📊 Transformações de Negócio"]
end

subgraph GOLD["🥇 Camada Gold"]
    F["💾 fact_waste_logistics.parquet"]
end

subgraph ANALYTICS["🦆 Motor Analítico DuckDB"]
    G["🧠 DuckDB<br/>Consultas OLAP"]
end

subgraph PRESENTATION["📈 Camada de Apresentação"]
    H["🌐 Dashboard Streamlit"]
    I["📄 PDF Executivo"]
    J["📑 PDF Analítico"]
    K["📥 Exportações CSV"]
end

subgraph FEATURES["🎯 Inteligência ESG"]
    L["♻️ Indicadores de Reciclagem"]
    M["🌍 Pegada de Carbono"]
    N["🚚 Performance Logística"]
    O["🚨 Auditoria e Detecção de Anomalias"]
end

A --> B
B --> C
C --> D
D --> E
E --> F

F --> G

G --> H
G --> I
G --> J
G --> K

H --> L
H --> M
H --> N
H --> O

style DG fill:#D6EAF8,stroke:#21618C,stroke-width:2px
style RAW fill:#FADBD8,stroke:#943126,stroke-width:2px
style DE fill:#FCF3CF,stroke:#B7950B,stroke-width:2px
style GOLD fill:#D5F5E3,stroke:#1E8449,stroke-width:2px
style ANALYTICS fill:#EBDEF0,stroke:#6C3483,stroke-width:2px
style PRESENTATION fill:#D4E6F1,stroke:#2471A3,stroke-width:2px
style FEATURES fill:#E8F8F5,stroke:#117A65,stroke-width:2px
```

### Camada de Infraestrutura (`config.py`)

Centraliza configurações e caminhos do projeto, eliminando valores hardcoded e garantindo portabilidade entre ambientes.

### Camada de Geração de Dados (`generate_data.py`)

Cria conjuntos de dados sintéticos de acordo com os parâmetros selecionados pelo usuário e os exporta em formato Parquet.

### Camada de Dados (`data_engine.py`)

Atua como o motor analítico da aplicação.

Responsabilidades:

* Validação de dados brutos
* Garantia da qualidade dos dados
* Geração da camada Gold
* Integração com DuckDB
* Proteção contra SQL Injection utilizando Prepared Statements

### Camada de Internacionalização (`i18n.py`)

Atua como Fonte Única da Verdade (*Single Source of Truth*) para:

* Rótulos da interface
* Idiomas
* Paletas de cores
* Configurações visuais

Toda a aplicação alterna dinamicamente entre Português e Inglês por meio deste módulo.

### Camada de Relatórios (`report_engine.py`)

Responsável pela geração de PDFs e arquivos CSV de forma independente da lógica do dashboard, mantendo a separação entre processamento analítico e apresentação.

---

# 📸 Prévia do Dashboard

## Página Visão Geral

<p align="center">
  <img src="docs/images/overview_pt.png" alt="Dashboard Visão Geral" width="90%">
</p>

## Página Comparativo Interno

<p align="center">
  <img src="docs/images/benchmarking_pt.png" alt="Dashboard Comparativo Interno" width="90%">
</p>

## Relatório Executivo

<p align="center">
  <img src="docs/images/executive_report_pt.png" alt="Relatório Executivo" width="90%">
</p>

## Relatório Analítico Completo

<p align="center">
  <img src="docs/images/analytical_report_pt.png" alt="Relatório Analítico Completo" width="90%">
</p>

---

# 🚀 Funcionalidades

## Dashboard Visão Geral

### Indicadores Executivos

* Massa Total Coletada (T)
* Gasto Logístico Total
* Pegada de Carbono (CO₂)
* Taxa de Reciclagem

### Auditoria de Conformidade ESG

Indicador dinâmico que avalia se a unidade selecionada atende à meta de reciclagem definida.

### Análise de Volume Operacional

Visualização temporal que acompanha o comportamento do volume descartado ao longo do tempo.

### Análise da Composição de Materiais

Gráfico de rosca detalhando a distribuição proporcional das categorias de materiais.

### Correlação de Escala Financeira

Gráfico de dispersão que avalia a eficiência do frete em relação à massa transportada.

### Tabela Consolidada de Métricas

Resumo contendo:

* Massa Total Coletada
* Gasto Logístico Total
* Taxa de Reciclagem
* Custo Relativo (BRL / T.KM)

---

## Comparativo Interno

### Rankings de Performance

Gráficos de barras horizontais comparando:

* Massa processada
* Custo relativo de transporte
* Desempenho de reciclagem

### Mapeamento Logístico 3D (Pydeck)

Visualização WebGL interativa exibindo as rotas de transporte entre as unidades operacionais e o centro consolidado.

### Detecção Estatística de Anomalias (+2 Sigma)

Mecanismo automatizado de auditoria que identifica transações com custos de transporte significativamente acima do padrão utilizando análise por desvio padrão.

### Rankings de Auditoria

Comparação das unidades em relação à meta de reciclagem selecionada.

---

## Filtros e Parâmetros

Os usuários podem filtrar os dados dinamicamente por:

* Idioma
* Meta de Reciclagem
* Categoria de Material
* Período
* Filial Operacional

---

# 📄 Relatórios e Exportações

## Relatório Executivo em PDF

Inclui:

* Massa Total Coletada
* Gasto Logístico Total
* Taxa de Conformidade da Rede
* Análise de Performance das Filiais
* Alertas de Auditoria

## Relatório Analítico Completo em PDF

Inclui:

* Indicadores Executivos
* Performance Operacional
* Composição dos Materiais
* Volume por Nó Operacional
* Correlação Financeira
* Rankings de Auditoria
* Alertas de Auditoria

## Exportações CSV

### Dataset Comparativo

Comparação entre unidades contendo:

* Massa Total Coletada
* Gasto Logístico
* Taxa de Reciclagem
* Custo Relativo (BRL / T.KM)

### Dataset Bruto de Transporte

Registros completos de transporte com indicadores de anomalia.

---

# 🛠️ Tecnologias Utilizadas

| Tecnologia     | Finalidade                 |
| -------------- | -------------------------- |
| Python         | Linguagem Principal        |
| Streamlit      | Interface do Dashboard     |
| DuckDB         | Motor Analítico            |
| Pandas         | Processamento de Dados     |
| Plotly Express | Visualizações Interativas  |
| Pydeck         | Análises Geoespaciais      |
| WeasyPrint     | Geração de PDF             |
| HTML/CSS       | Templates de Relatórios    |
| Matplotlib     | Gráficos para Relatórios   |
| Seaborn        | Visualizações Estatísticas |

---

# ⚙️ Instalação e Execução

## Pré-requisitos

* Python 3.10+

### 1. Clonar o Repositório

```bash
git clone https://github.com/seu-usuario/logistics-and-ewaste-project.git

cd logistics-and-ewaste-project
```

### 2. Criar Ambiente Virtual

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 4. Gerar Dados de Exemplo

```bash
python scripts/generate_data.py
```

> O motor de dados valida automaticamente o conjunto gerado e cria a camada analítica Gold (`fact_waste_logistics.parquet`) durante a primeira execução.

### 5. Executar a Aplicação

```bash
streamlit run src/app.py
```

---

# 🎯 Objetivos de Aprendizado

Este projeto foi desenvolvido para demonstrar experiência prática com:

* Engenharia de Dados
* Arquitetura Medalhão
* DuckDB
* Dashboards Analíticos
* ESG Analytics
* Modelagem de Dados
* Relatórios Automatizados
* Desenvolvimento com Streamlit
* Data Storytelling

---

# 🔮 Melhorias Futuras

Possíveis evoluções do projeto incluem:

* Ingestão de dados em tempo real
* Implantação em nuvem
* Autenticação e controle de acesso
* Simulações de cenários ESG
* Monitoramento automatizado da qualidade dos dados
* Análises interativas do tipo what-if

---

# 🙏 Agradecimentos

Este projeto foi criado como parte de uma jornada de aprendizado e construção de portfólio focada em Engenharia de Dados, Analytics Engineering e soluções de Business Intelligence orientadas a ESG.
