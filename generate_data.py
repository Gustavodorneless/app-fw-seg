import pandas as pd
import numpy as np

# 1. Dados de Produtos
produtos_data = {
    'ID_Produto': [101, 102, 103, 104, 105, 106],
    'Nome': ['Câmera IP Wi-Fi', 'Sensor de Presença Infravermelho', 'Central de Alarme 8 Zonas', 'Fechadura Digital Biométrica', 'Sirene de Alto Volume', 'Cabo Coaxial 100m'],
    'Descricao': ['Câmera 1080p com visão noturna', 'Sensor sem fio, ângulo de 110 graus', 'Central com discadora GSM', 'Acesso por biometria e senha', '120dB, uso interno/externo', 'Rolo de 100 metros, alta qualidade'],
    'Preco_Base': [199.90, 59.50, 450.00, 780.00, 85.00, 120.00]
}
df_produtos = pd.DataFrame(produtos_data)

# 2. Dados de Lojas
lojas_data = {
    'ID_Loja': [1, 2, 3],
    'Nome_Loja': ['Matriz - Centro', 'Filial - Zona Sul', 'Filial - Zona Oeste'],
    'Endereco': ['Rua Principal, 100', 'Av. Atlântica, 500', 'Estrada Velha, 300']
}
df_lojas = pd.DataFrame(lojas_data)

# 3. Dados de Estoque e Preços (simulando variações)
estoque_precos_list = []
np.random.seed(42) # Para reprodutibilidade

for prod_id, preco_base in zip(df_produtos['ID_Produto'], df_produtos['Preco_Base']):
    for loja_id in df_lojas['ID_Loja']:
        # Simular variação de preço (até +/- 5%)
        variacao_preco = np.random.uniform(-0.05, 0.05)
        preco_venda = round(preco_base * (1 + variacao_preco), 2)
        
        # Simular estoque (alguns produtos podem estar indisponíveis em algumas lojas)
        if np.random.rand() < 0.1: # 10% de chance de estar indisponível
            estoque = 0
        else:
            estoque = np.random.randint(5, 50)
            
        estoque_precos_list.append({
            'ID_Produto': prod_id,
            'ID_Loja': loja_id,
            'Preco_Venda': preco_venda,
            'Estoque': estoque
        })

df_estoque_precos = pd.DataFrame(estoque_precos_list)

# Salvar em um arquivo Excel com múltiplas abas
with pd.ExcelWriter('data.xlsx', engine='openpyxl') as writer:
    df_produtos.to_excel(writer, sheet_name='Produtos', index=False)
    df_lojas.to_excel(writer, sheet_name='Lojas', index=False)
    df_estoque_precos.to_excel(writer, sheet_name='Estoque_Precos', index=False)

print("Arquivo 'data.xlsx' gerado com sucesso.")
