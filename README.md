# Desafio Técnico Vobys - ETL de Gestão de Pessoas

Este projeto apresenta uma solução de **ETL (Extract, Transform, Load)** desenvolvida para a migração de dados de servidores públicos para um sistema de gestão centralizado (Oracle/Simulado).

A arquitetura foi desenhada com foco em **integridade, idempotência e conformidade**, simulando o cenário de implantação para 166.000 servidores do estado de Goiás e preparando o terreno para o eSocial.

## 📋 Funcionalidades e Critérios Atendidos

A solução cobre os requisitos técnicos do teste garantindo segurança jurídica e técnica:

* **Normalização de Dados:** Modelagem relacional (`models.py`) separando entidades `Servidores` e `Órgãos`, utilizando *Foreign Keys* para integridade referencial.
* **Integridade e Idempotência:** O sistema verifica duplicidade antes da inserção. Pode ser executado múltiplas vezes sem duplicar registros no banco.
* **Lógica de Upsert (eSocial):** Atendendo à necessidade de migração paralela, o sistema detecta se o servidor já existe. Se houver mudança nos dados (ex: Nome), ele realiza o **UPDATE** e gera um log de alteração para auditoria.
* **Detecção de Erros:** Registros com falha de validação (ex: CPF inválido) são segregados em um relatório CSV, garantindo que o pipeline não pare por "dados sujos".
* **Padronização:** Higienização de strings (Caixa alta, remoção de caracteres especiais).

## 🛠 Tecnologias Utilizadas

* **Python 3.x:** Linguagem principal.
* **SQLAlchemy (ORM):** Abstração do banco de dados (permitindo troca transparente entre SQLite e Oracle).
* **Pandas:** Manipulação de dados e geração de relatórios.
* **Faker:** Geração de massa de dados realista baseada no Anexo I do edital.

## 🚀 Como Executar o Projeto

1. **Instale as dependências:**

    pip install -r requirements.txt

2. **Gere a massa de dados (Opcional):**
O script abaixo cria o arquivo `dados_servidores_governo.csv` com dados baseados na volumetria real dos órgãos de Goiás.

    python gerar_massa.py

3. **Execute a Migração ETL:**
Este script lê o CSV, valida os dados e popula o banco de dados `banco_governo.db`.

    python etl.py

## 📂 Estrutura do Repositório

* `etl.py`: Script principal de orquestração da migração. Contém a lógica de validação e *Upsert*.
* `models.py`: Definição das tabelas (`ORM`) e conexão com o banco.
* `gerar_massa.py`: Gerador de dados sintéticos para teste de carga e validação.
* `requirements.txt`: Lista de bibliotecas necessárias.
* `relatorio_erros.csv`: (Gerado após execução) Lista de registros rejeitados.
* `log_alteracoes.csv`: (Gerado após execução) Histórico de mudanças para o eSocial.

## 📊 Decisões de Design

* **Abordagem Code-First:** Utilização de ORM para garantir versionamento do schema do banco.
* **Tratamento de Exceção Granular:** O uso de blocos `try/except` dentro do loop de processamento garante a robustez da execução, impedindo que falhas pontuais abortem a migração.
* **Separação de Responsabilidades:** Validação de regras de negócio na camada de aplicação antes da persistência.

---
*Teste prático realizado por Leonardo Nunes*
