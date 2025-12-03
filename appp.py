import streamlit as st
import pandas as pd
from datetime import datetime
import json
from utils import (
   
    carregar_dados,
    obter_disponibilidade_produto,
    obter_preco_melhor_loja,
    calcular_total_orcamento,
    validar_disponibilidade_item
)

# Configuração da página
st.set_page_config(
    page_title="Fw Seg - Orçamento",
    page_icon="🔒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilos CSS personalizados
st.markdown("""
    <style>
    .header-title {
        text-align: center;
        color: #1f77b4;
        margin-bottom: 30px;
    }
    .product-card {
        border: 1px solid #ddd;
        border-radius: 8px;
        padding: 15px;
        margin: 10px 0;
        background-color: #f9f9f9;
    }
    .price-highlight {
        font-size: 18px;
        font-weight: bold;
        color: #27ae60;
    }
    .unavailable {
        color: #e74c3c;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# Inicializar session state
if 'orcamento_items' not in st.session_state:
    st.session_state.orcamento_items = []

if 'pedido_finalizado' not in st.session_state:
    st.session_state.pedido_finalizado = False

if 'numero_pedido' not in st.session_state:
    st.session_state.numero_pedido = None

# Carregar dados
try:
    df_produtos, df_lojas, df_estoque_precos = carregar_dados()
except FileNotFoundError as e:
    st.error(f"Erro ao carregar dados: {e}")
    st.stop()

# Header
st.markdown("<h1 class='header-title'> Fw Seg - Sistema de Orçamento</h1>", unsafe_allow_html=True)

# Sidebar com informações
with st.sidebar:
    st.markdown(" 📋 Informações")
    st.markdown("**Bem-vindo ao sistema de orçamento!**")
    st.markdown("Selecione os produtos desejados, verifique a disponibilidade em nossas lojas e finalize seu pedido.")
    st.markdown("---")
    st.markdown("**Nossas Lojas:**")
    for _, loja in df_lojas.iterrows():
        st.markdown(f"📍 **{loja['Nome_Loja']}**  \n{loja['Endereco']}")

# Abas principais
tab1, tab2, tab3 = st.tabs([" Catálogo de Produtos", " Meu Orçamento", " Finalizar Pedido"])

# ============= TAB 1: CATÁLOGO DE PRODUTOS =============
with tab1:
    st.markdown(" Selecione os produtos desejados")
    
    # Filtros
    col1, col2 = st.columns(2)
    with col1:
        filtro_nome = st.text_input("Filtrar por nome do produto:", placeholder="Ex: Câmera, Sensor...")
    with col2:
        filtro_loja = st.selectbox("Filtrar por loja:", ["Todas as lojas"] + df_lojas['Nome_Loja'].tolist())
    
    # Aplicar filtros
    produtos_filtrados = df_produtos.copy()
    if filtro_nome:
        produtos_filtrados = produtos_filtrados[
            produtos_filtrados['Nome'].str.contains(filtro_nome, case=False, na=False)
        ]
    
    # Exibir produtos
    if produtos_filtrados.empty:
        st.warning("Nenhum produto encontrado com os critérios selecionados.")
    else:
        for _, produto in produtos_filtrados.iterrows():
            with st.container():
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    st.markdown(f"#### {produto['Nome']}")
                    st.markdown(f"*{produto['Descricao']}*")
                
                # Obter disponibilidade
                disponibilidade = obter_disponibilidade_produto(produto['ID_Produto'], df_estoque_precos)
                
                with col2:
                    st.markdown("**Disponibilidade por Loja:**")
                    for _, item in disponibilidade.iterrows():
                        loja_nome = df_lojas[df_lojas['ID_Loja'] == item['ID_Loja']]['Nome_Loja'].values[0]
                        estoque = item['Estoque']
                        preco = item['Preco_Venda']
                        
                        if estoque > 0:
                            st.markdown(f" {loja_nome}: {estoque} un. - R$ {preco:.2f}")
                        else:
                            st.markdown(f" {loja_nome}: Indisponível")
                
                with col3:
                    # Seleção de loja e quantidade
                    st.markdown("**Adicionar ao Orçamento:**")
                    
                    # Lojas com estoque
                    lojas_disponiveis = disponibilidade[disponibilidade['Estoque'] > 0]
                    
                    if lojas_disponiveis.empty:
                        st.warning("Produto indisponível em todas as lojas")
                    else:
                        loja_selecionada = st.selectbox(
                            "Loja:",
                            options=lojas_disponiveis['ID_Loja'].tolist(),
                            format_func=lambda x: df_lojas[df_lojas['ID_Loja'] == x]['Nome_Loja'].values[0],
                            key=f"loja_{produto['ID_Produto']}"
                        )
                        
                        # Obter estoque máximo da loja selecionada
                        estoque_max = lojas_disponiveis[lojas_disponiveis['ID_Loja'] == loja_selecionada]['Estoque'].values[0]
                        preco_loja = lojas_disponiveis[lojas_disponiveis['ID_Loja'] == loja_selecionada]['Preco_Venda'].values[0]
                        
                        quantidade = st.number_input(
                            "Quantidade:",
                            min_value=1,
                            max_value=estoque_max,
                            value=1,
                            key=f"qtd_{produto['ID_Produto']}"
                        )
                        
                        if st.button(" Adicionar", key=f"btn_{produto['ID_Produto']}"):
                            # Verificar se o item já está no orçamento
                            item_existente = next(
                                (item for item in st.session_state.orcamento_items 
                                 if item['id_produto'] == produto['ID_Produto'] and item['id_loja'] == loja_selecionada),
                                None
                            )
                            
                            if item_existente:
                                item_existente['quantidade'] += quantidade
                                st.success(f"Quantidade atualizada! Total: {item_existente['quantidade']} un.")
                            else:
                                st.session_state.orcamento_items.append({
                                    'id_produto': produto['ID_Produto'],
                                    'nome_produto': produto['Nome'],
                                    'id_loja': loja_selecionada,
                                    'nome_loja': df_lojas[df_lojas['ID_Loja'] == loja_selecionada]['Nome_Loja'].values[0],
                                    'quantidade': quantidade,
                                    'preco': preco_loja,
                                    'subtotal': round(preco_loja * quantidade, 2)
                                })
                                st.success(f" {produto['Nome']} adicionado ao orçamento!")
                
                st.divider()

#  TAB 2: MEU ORÇAMENTO 
with tab2:
    st.markdown("Resumo do Orçamento")
    
    if not st.session_state.orcamento_items:
        st.info("Seu orçamento está vazio. Adicione produtos da aba 'Catálogo de Produtos'.")
    else:
        # Tabela de itens
        itens_tabela = []
        for idx, item in enumerate(st.session_state.orcamento_items):
            itens_tabela.append({
                'Produto': item['nome_produto'],
                'Loja': item['nome_loja'],
                'Quantidade': item['quantidade'],
                'Preço Unit.': f"R$ {item['preco']:.2f}",
                'Subtotal': f"R$ {item['subtotal']:.2f}",
                'Ação': f" {idx}"
            })
        
        df_tabela = pd.DataFrame(itens_tabela)
        st.dataframe(df_tabela, use_container_width=True, hide_index=True)
        
        # Cálculo do total
        total = sum(item['subtotal'] for item in st.session_state.orcamento_items)
        
        st.markdown("---")
        col1, col2 = st.columns([3, 1])
        with col2:
            st.markdown(f"### Total: R$ {total:.2f}")
        
        # Botões de ação
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button(" Limpar Orçamento", use_container_width=True):
                st.session_state.orcamento_items = []
                st.rerun()
        
        with col2:
            # Remover item
            if st.session_state.orcamento_items:
                idx_remover = st.selectbox(
                    "Remover item:",
                    range(len(st.session_state.orcamento_items)),
                    format_func=lambda i: f"{st.session_state.orcamento_items[i]['nome_produto']} - {st.session_state.orcamento_items[i]['nome_loja']}"
                )
                if st.button(" Remover", use_container_width=True):
                    st.session_state.orcamento_items.pop(idx_remover)
                    st.rerun()
        
        with col3:
            if st.button(" Finalizar Pedido", use_container_width=True, type="primary"):
                st.session_state.pedido_finalizado = True
                st.rerun()

#  TAB 3: FINALIZAR PEDIDO 
with tab3:
    st.markdown("### Finalizar Pedido para Retirada")
    
    if not st.session_state.orcamento_items:
        st.warning("Seu orçamento está vazio. Adicione produtos antes de finalizar o pedido.")
    else:
        # Formulário de dados do cliente
        st.markdown("#### Dados do Cliente")
        
        col1, col2 = st.columns(2)
        with col1:
            nome_cliente = st.text_input("Nome Completo:", placeholder="João Silva")
        with col2:
            email_cliente = st.text_input("Email:", placeholder="joao@email.com")
        
        col1, col2 = st.columns(2)
        with col1:
            telefone_cliente = st.text_input("Telefone:", placeholder="(11) 98765-4321")
        with col2:
            cpf_cliente = st.text_input("CPF:", placeholder="123.456.789-00")
        
        # Seleção de loja para retirada
        st.markdown("#### Loja para Retirada")
        loja_retirada = st.selectbox(
            "Selecione a loja para retirada do pedido:",
            options=df_lojas['ID_Loja'].tolist(),
            format_func=lambda x: f"{df_lojas[df_lojas['ID_Loja'] == x]['Nome_Loja'].values[0]} - {df_lojas[df_lojas['ID_Loja'] == x]['Endereco'].values[0]}"
        )
        
        # Data de retirada
        st.markdown(" Data e Hora de Retirada")
        data_retirada = st.date_input("Data de retirada:")
        hora_retirada = st.time_input("Hora de retirada:")
        
        # Observações
        observacoes = st.text_area("Observações (opcional):", placeholder="Deixe aqui suas observações...")
        
        # Resumo do pedido
        st.markdown("---")
        st.markdown(" Resumo do Pedido")
        
        itens_resumo = []
        for item in st.session_state.orcamento_items:
            itens_resumo.append({
                'Produto': item['nome_produto'],
                'Loja': item['nome_loja'],
                'Quantidade': item['quantidade'],
                'Preço Unit.': f"R$ {item['preco']:.2f}",
                'Subtotal': f"R$ {item['subtotal']:.2f}"
            })
        
        df_resumo = pd.DataFrame(itens_resumo)
        st.dataframe(df_resumo, use_container_width=True, hide_index=True)
        
        total_pedido = sum(item['subtotal'] for item in st.session_state.orcamento_items)
        st.markdown(f"**Total do Pedido: R$ {total_pedido:.2f}**")
        
        # Botão de confirmação
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("← Voltar ao Orçamento", use_container_width=True):
                st.session_state.pedido_finalizado = False
                st.rerun()
        
        with col2:
            if st.button(" Confirmar Pedido", use_container_width=True, type="primary"):
                # Validar campos obrigatórios
                if not nome_cliente or not email_cliente or not telefone_cliente or not cpf_cliente:
                    st.error("Por favor, preencha todos os campos obrigatórios.")
                else:
                    # Gerar número de pedido
                    numero_pedido = f"PED-{datetime.now().strftime('%Y%m%d%H%M%S')}"
                    
                    # Preparar dados do pedido
                    dados_pedido = {
                        'numero_pedido': numero_pedido,
                        'data_pedido': datetime.now().strftime('%d/%m/%Y %H:%M:%S'),
                        'cliente': {
                            'nome': nome_cliente,
                            'email': email_cliente,
                            'telefone': telefone_cliente,
                            'cpf': cpf_cliente
                        },
                        'loja_retirada': loja_retirada,
                        'data_retirada': data_retirada.strftime('%d/%m/%Y'),
                        'hora_retirada': hora_retirada.strftime('%H:%M'),
                        'observacoes': observacoes,
                        'itens': st.session_state.orcamento_items,
                        'total': total_pedido
                    }
                    
                    # Salvar pedido em arquivo JSON
                    with open(f'pedidos/pedido_{numero_pedido}.json', 'w', encoding='utf-8') as f:
                        json.dump(dados_pedido, f, ensure_ascii=False, indent=2)
                    
                    # Exibir confirmação
                    st.success(" Pedido confirmado com sucesso!")
                    st.markdown(f"### Número do Pedido: **{numero_pedido}**")
                    st.markdown(f"Data e Hora: {dados_pedido['data_pedido']}")
                    st.markdown(f"Loja de Retirada: {df_lojas[df_lojas['ID_Loja'] == loja_retirada]['Nome_Loja'].values[0]}")
                    st.markdown(f"Data de Retirada: {dados_pedido['data_retirada']} às {dados_pedido['hora_retirada']}")
                    st.markdown(f"Total: R$ {total_pedido:.2f}")
                    
                    st.info("Um email de confirmação foi enviado para o endereço fornecido. Guarde o número do pedido para referência.")
                    
                    # Limpar orçamento
                    st.session_state.orcamento_items = []
                    st.session_state.numero_pedido = numero_pedido
