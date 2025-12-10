import pandas as pd
import random
from faker import Faker
import math

# Configuração
fake = Faker('pt_BR')
Faker.seed(42)

def gerar_dados():
    # FATOR DE AMOSTRA: 1% (Mantido para performance na demo)
    # Se quiser gerar o volume real total (166 mil), mude para 1.0
    FATOR_AMOSTRA = 0.01 
    
    print(f"Iniciando geração de dados (Amostra: {FATOR_AMOSTRA*100}%)...")

    # LISTA COMPLETA CONFORME ANEXO I DO TESTE
    # Dados extraídos da Tabela de Órgãos
    ESTRUTURA_ORGAOS = {
        "CGE": 199, 
        "PGE": 367, 
        "SEAD": 2692, 
        "ECONOMIA": 3108, 
        "DETRAN": 1274,
        "SSP": 1586, 
        "CBM": 2675, 
        "DGPP": 3316, 
        "DGPC": 4738, 
        "SES": 7589,
        "PM": 11647, 
        "SEDF": 38, 
        "FAPEG": 78, 
        "SECOM": 110, 
        "VICEGOV": 111,
        "GOIAS TURISMO": 111, 
        "SERINT": 129, 
        "SEINFRA": 130, 
        "CASA CIVIL": 138,
        "SEAPA": 152, 
        "SECTI": 178, 
        "JUCEG": 188, 
        "AGR": 192, 
        "SIC": 206,
        "RETOMADA": 253, 
        "SECULT": 259, 
        "SEEL": 385, 
        "ABC": 390, 
        "SECAMI": 460,
        "SEMAD": 522, 
        "SGG": 577, 
        "GOINFRA": 737, 
        "EMATER": 828, 
        "DPE-GO": 845,
        "SEDS": 966, 
        "AGRODEFESA": 1004, 
        "UEG": 2001, 
        "SEDUC": 44981, 
        "GOIASPREV": 71101
    }

    data = []

    # Itera sobre todos os órgãos da tabela completa
    for orgao, qtd_real in ESTRUTURA_ORGAOS.items():
        # Define quantos gerar baseado na amostragem (arredondando para cima)
        qtd_gerar = math.ceil(qtd_real * FATOR_AMOSTRA)
        
        for _ in range(qtd_gerar):
            cpf_raw = fake.cpf()
            
            # Inserção de Erro: Formatação (remove pontuação aleatoriamente)
            if random.random() < 0.10: 
                cpf_raw = cpf_raw.replace(".", "").replace("-", "")
            
            # Inserção de Erro: Integridade (CPF Inválido proposital)
            if random.random() < 0.01:
                cpf_raw = "111.222.333" 

            row = {
                'nome_completo': fake.name().upper(),
                'cpf': cpf_raw,
                'cargo': fake.job(),
                'orgao_origem': orgao,
                'salario': round(random.uniform(2000, 15000), 2),
                'data_admissao': fake.date_this_decade().strftime('%d/%m/%Y'),
                'email': fake.email()
            }
            
            # Inserção de Erro: Duplicidade (Simula erro na fonte de dados)
            if len(data) > 0 and random.random() < 0.02:
                duplicata = data[-1].copy()
                data.append(duplicata)
                
            data.append(row)

    # Gera o DataFrame e salva o CSV
    df = pd.DataFrame(data)
    filename = "dados_servidores_governo.csv"
    df.to_csv(filename, index=False, sep=';', encoding='utf-8')
    
    print(f"Sucesso! Arquivo '{filename}' gerado.")
    print(f"Total de registros gerados: {len(df)}")
    print("Todos os órgãos do Anexo I foram processados.")

if __name__ == "__main__":
    gerar_dados()
