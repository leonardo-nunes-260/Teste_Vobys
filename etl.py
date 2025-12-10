import pandas as pd
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os
import sys

# Importa as configurações do arquivo models.py
try:
    from models import engine, Servidor, Orgao, criar_tabelas
except ImportError:
    # Garante que roda mesmo se executar fora da pasta
    sys.path.append(os.getcwd())
    from models import engine, Servidor, Orgao, criar_tabelas

def executar_etl():
    # Garante que as tabelas existem antes de começar
    criar_tabelas()
    
    Session = sessionmaker(bind=engine)
    session = Session()

    # Verifica se o arquivo existe
    arquivo_fonte = "dados_servidores_governo.csv"
    if not os.path.exists(arquivo_fonte):
        print(f"ERRO: Arquivo '{arquivo_fonte}' não encontrado. Rode o 'gerar_massa.py' primeiro.")
        return

    df_origem = pd.read_csv(arquivo_fonte, sep=';')
    
    relatorio_erros = []
    relatorio_mudancas = []
    metricas = {"sucesso": 0, "erro": 0, "atualizado": 0, "ignorado": 0}

    print(f"Iniciando migração de {len(df_origem)} registros...")

    for index, row in df_origem.iterrows():
        # Transformação e Padronização [cite: 16]
        cpf_limpo = str(row['cpf']).replace('.', '').replace('-', '').strip()
        nome_padronizado = str(row['nome_completo']).upper().strip()
        nome_orgao = str(row['orgao_origem']).upper().strip()

        # Detecção de Erro [cite: 15]
        if len(cpf_limpo) != 11 or not cpf_limpo.isdigit():
            relatorio_erros.append({"linha": index + 2, "erro": "CPF Inválido", "dado": row['cpf']})
            metricas["erro"] += 1
            continue

        try:
            # Verifica/Cria Órgão
            orgao_db = session.query(Orgao).filter_by(sigla=nome_orgao).first()
            if not orgao_db:
                orgao_db = Orgao(sigla=nome_orgao)
                session.add(orgao_db)
                session.commit()

            # Lógica de UPSERT (Integridade e eSocial) [cite: 14]
            servidor_existente = session.query(Servidor).filter_by(cpf=cpf_limpo).first()

            if servidor_existente:
                if servidor_existente.nome != nome_padronizado:
                    # Log de Alteração (Histórico)
                    relatorio_mudancas.append({
                        "cpf": cpf_limpo, "campo": "nome", 
                        "antes": servidor_existente.nome, "depois": nome_padronizado,
                        "data": datetime.now()
                    })
                    servidor_existente.nome = nome_padronizado
                    metricas["atualizado"] += 1
                else:
                    metricas["ignorado"] += 1
            else:
                novo = Servidor(cpf=cpf_limpo, nome=nome_padronizado, 
                                cargo=row['cargo'], salario=row['salario'], 
                                orgao_id=orgao_db.id)
                session.add(novo)
                metricas["sucesso"] += 1

            # Commit parcial (Robustez) [cite: 17]
            if index % 100 == 0: session.commit()

        except Exception as e:
            session.rollback()
            relatorio_erros.append({"linha": index + 2, "erro": str(e), "dado": cpf_limpo})
            metricas["erro"] += 1

    session.commit()

    # Gera relatórios finais [cite: 15, 18]
    pd.DataFrame(relatorio_erros).to_csv("relatorio_erros.csv", index=False)
    pd.DataFrame(relatorio_mudancas).to_csv("log_alteracoes.csv", index=False)
    
    print("\n=== RELATÓRIO FINAL ===")
    print(f"Novos: {metricas['sucesso']} | Atualizados: {metricas['atualizado']}")
    print(f"Ignorados: {metricas['ignorado']} | Erros: {metricas['erro']}")

if __name__ == "__main__":
    executar_etl()
