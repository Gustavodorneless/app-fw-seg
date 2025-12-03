import pandas as pd
import os

def carregar_dados():
    """Carrega os dados do arquivo Excel."""
    arquivo_dados = 'data.xlsx'
    
    if not os.path.exists(arquivo_dados):
        raise FileNotFoundError(f"Arquivo {arquivo_dados} não encontrado. Execute generate_data.py primeiro.")
    
    df_produtos = pd.read_excel(arquivo_dados, sheet_name='Produtos')
    df_lojas = pd.read_excel(arquivo_dados, sheet_name='Lojas')
    df_estoque_precos = pd.read_excel(arquivo_dados, sheet_name='Estoque_Precos')
    
    return df_produtos, df_lojas, df_estoque_precos

def obter_disponibilidade_produto(id_produto, df_estoque_precos):
    """Retorna informações de disponibilidade e preço de um produto em todas as lojas."""
    dados = df_estoque_precos[df_estoque_precos['ID_Produto'] == id_produto].copy()
    return dados

def obter_preco_melhor_loja(id_produto, df_estoque_precos):
    """Retorna o menor preço disponível para um produto."""
    dados = df_estoque_precos[
        (df_estoque_precos['ID_Produto'] == id_produto) & 
        (df_estoque_precos['Estoque'] > 0)
    ]
    
    if dados.empty:
        return None, None
    
    melhor = dados.loc[dados['Preco_Venda'].idxmin()]
    return melhor['Preco_Venda'], melhor['ID_Loja']

def calcular_total_orcamento(itens_orcamento, df_estoque_precos):
    """Calcula o total do orçamento com base nos itens selecionados."""
    total = 0.0
    for item in itens_orcamento:
        preco = item['preco']
        quantidade = item['quantidade']
        total += preco * quantidade
    
    return round(total, 2)

def validar_disponibilidade_item(id_produto, quantidade, id_loja, df_estoque_precos):
    """Valida se a quantidade solicitada está disponível na loja."""
    dados = df_estoque_precos[
        (df_estoque_precos['ID_Produto'] == id_produto) & 
        (df_estoque_precos['ID_Loja'] == id_loja)
    ]
    
    if dados.empty:
        return False, "Produto não encontrado nesta loja"
    
    estoque = dados.iloc[0]['Estoque']
    if quantidade > estoque:
        return False, f"Quantidade solicitada ({quantidade}) excede o estoque ({estoque})"
    
    return True, "OK"
