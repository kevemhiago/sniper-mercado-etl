import yfinance as yf
import pandas as pd
import psycopg2
from datetime import datetime

# 1. Configuração do Banco
conn = psycopg2.connect(
    host="localhost",
    database="postgres",
    user="postgres",
    password="Clear21!" 
)
cursor = conn.cursor()

# Lista de Ativos para analisar (Pode adicionar mais se quiser!)
ativos = ['PETR4.SA', 'VALE3.SA', 'ITUB4.SA', 'BTC-USD']

print("🚀 INICIANDO ANÁLISE DE MERCADO PROFISSIONAL...")

for ativo in ativos:
    print(f"📊 Baixando dados do ativo: {ativo}...")
    
    # 2. EXTRAÇÃO (Extract) - Baixa 2 anos de dados
    dados = yf.download(ativo, period="2y", interval="1d", progress=False)
    
    # 3. TRANSFORMAÇÃO (Transform) - Cria inteligência
    # Calcula Médias Móveis (Indicadores Técnicos)
    dados['Media_Curta'] = dados['Close'].rolling(window=9).mean()
    dados['Media_Longa'] = dados['Close'].rolling(window=21).mean()
    
    # Limpa dias vazios (o começo do cálculo sempre fica vazio)
    dados = dados.dropna()

    print(f"   > Calculando indicadores para {len(dados)} dias de pregão...")

    # 4. CARGA (Load) - Salva no Banco
    for data, linha in dados.iterrows():
        fechamento = float(linha['Close'].iloc[0]) # Garante que é número
        media_curta = float(linha['Media_Curta'].iloc[0])
        media_longa = float(linha['Media_Longa'].iloc[0])
        
        # Lógica de Tendência (Cruzamento de Médias)
        tendencia = "ALTA" if media_curta > media_longa else "BAIXA"
        
        # Insere no Banco
        cursor.execute("""
            INSERT INTO analise_mercado (data_gafico, ativo, fechamento, media_curta, media_longa, tendencia)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (data, ativo, fechamento, media_curta, media_longa, tendencia))

    conn.commit()
    print(f"   ✅ {ativo}: Dados salvos com sucesso!")

cursor.close()
conn.close()
print("\n🏆 FIM DO PROCESSO ETL. DADOS PRONTOS PARA O DASHBOARD!")