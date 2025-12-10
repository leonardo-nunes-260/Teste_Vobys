from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

# Definição das Tabelas (Normalização) [cite: 13]
class Orgao(Base):
    __tablename__ = 'tb_orgaos'
    id = Column(Integer, primary_key=True)
    sigla = Column(String(50), unique=True, nullable=False)

class Servidor(Base):
    __tablename__ = 'tb_servidores'
    id = Column(Integer, primary_key=True)
    cpf = Column(String(14), unique=True, nullable=False) # Integridade [cite: 14]
    nome = Column(String(150), nullable=False)
    cargo = Column(String(100))
    salario = Column(Float)
    orgao_id = Column(Integer, ForeignKey('tb_orgaos.id'))
    orgao = relationship("Orgao")

# Configuração do Banco (Abstração para troca fácil entre SQLite/Oracle)
engine = create_engine('sqlite:///banco_governo.db', echo=False)

def criar_tabelas():
    Base.metadata.create_all(engine)

if __name__ == "__main__":
    criar_tabelas()
    print("Tabelas criadas com sucesso!")
