import json
import os
from datetime import datetime
import pandas as pd

class PedidosManager:
    """Gerenciador de pedidos para o sistema de orçamento."""
    
    def __init__(self, diretorio_pedidos='pedidos'):
        self.diretorio_pedidos = diretorio_pedidos
        if not os.path.exists(diretorio_pedidos):
            os.makedirs(diretorio_pedidos)
    
    def salvar_pedido(self, dados_pedido):
        """Salva um pedido em arquivo JSON."""
        numero_pedido = dados_pedido['numero_pedido']
        caminho_arquivo = os.path.join(self.diretorio_pedidos, f'pedido_{numero_pedido}.json')
        
        try:
            with open(caminho_arquivo, 'w', encoding='utf-8') as f:
                json.dump(dados_pedido, f, ensure_ascii=False, indent=2)
            return True, f"Pedido {numero_pedido} salvo com sucesso."
        except Exception as e:
            return False, f"Erro ao salvar pedido: {str(e)}"
    
    def carregar_pedido(self, numero_pedido):
        """Carrega um pedido do arquivo JSON."""
        caminho_arquivo = os.path.join(self.diretorio_pedidos, f'pedido_{numero_pedido}.json')
        
        if not os.path.exists(caminho_arquivo):
            return None, "Pedido não encontrado."
        
        try:
            with open(caminho_arquivo, 'r', encoding='utf-8') as f:
                dados_pedido = json.load(f)
            return dados_pedido, "Pedido carregado com sucesso."
        except Exception as e:
            return None, f"Erro ao carregar pedido: {str(e)}"
    
    def listar_pedidos(self):
        """Lista todos os pedidos salvos."""
        pedidos = []
        
        if not os.path.exists(self.diretorio_pedidos):
            return pedidos
        
        for arquivo in os.listdir(self.diretorio_pedidos):
            if arquivo.startswith('pedido_') and arquivo.endswith('.json'):
                numero_pedido = arquivo.replace('pedido_', '').replace('.json', '')
                pedidos.append(numero_pedido)
        
        return sorted(pedidos, reverse=True)
    
    def gerar_relatorio_pedidos(self):
        """Gera um relatório de todos os pedidos."""
        pedidos = self.listar_pedidos()
        relatorio = []
        
        for numero_pedido in pedidos:
            dados, _ = self.carregar_pedido(numero_pedido)
            if dados:
                relatorio.append({
                    'Número do Pedido': numero_pedido,
                    'Data': dados.get('data_pedido', 'N/A'),
                    'Cliente': dados.get('cliente', {}).get('nome', 'N/A'),
                    'Email': dados.get('cliente', {}).get('email', 'N/A'),
                    'Total': f"R$ {dados.get('total', 0):.2f}",
                    'Loja': dados.get('loja_retirada', 'N/A'),
                    'Data Retirada': dados.get('data_retirada', 'N/A')
                })
        
        return pd.DataFrame(relatorio) if relatorio else pd.DataFrame()
    
    def gerar_numero_pedido(self):
        """Gera um número de pedido único."""
        return f"PED-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    def validar_pedido(self, dados_pedido):
        """Valida os dados do pedido."""
        erros = []
        
        # Validar cliente
        cliente = dados_pedido.get('cliente', {})
        if not cliente.get('nome'):
            erros.append("Nome do cliente é obrigatório.")
        if not cliente.get('email'):
            erros.append("Email do cliente é obrigatório.")
        if not cliente.get('telefone'):
            erros.append("Telefone do cliente é obrigatório.")
        if not cliente.get('cpf'):
            erros.append("CPF do cliente é obrigatório.")
        
        # Validar itens
        itens = dados_pedido.get('itens', [])
        if not itens:
            erros.append("O pedido deve conter pelo menos um item.")
        
        # Validar datas
        if not dados_pedido.get('data_retirada'):
            erros.append("Data de retirada é obrigatória.")
        
        return len(erros) == 0, erros
    
    def exportar_pedido_pdf(self, numero_pedido, caminho_saida=None):
        """Exporta um pedido para PDF (requer reportlab)."""
        dados, mensagem = self.carregar_pedido(numero_pedido)
        
        if not dados:
            return False, mensagem
        
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib import colors
            
            if caminho_saida is None:
                caminho_saida = os.path.join(self.diretorio_pedidos, f'pedido_{numero_pedido}.pdf')
            
            # Criar documento
            doc = SimpleDocTemplate(caminho_saida, pagesize=letter)
            elementos = []
            estilos = getSampleStyleSheet()
            
            # Título
            titulo = Paragraph(f"<b>Pedido #{numero_pedido}</b>", estilos['Heading1'])
            elementos.append(titulo)
            elementos.append(Spacer(1, 0.2 * inch))
            
            # Dados do cliente
            cliente = dados.get('cliente', {})
            info_cliente = f"""
            <b>Cliente:</b> {cliente.get('nome', 'N/A')}<br/>
            <b>Email:</b> {cliente.get('email', 'N/A')}<br/>
            <b>Telefone:</b> {cliente.get('telefone', 'N/A')}<br/>
            <b>CPF:</b> {cliente.get('cpf', 'N/A')}
            """
            elementos.append(Paragraph(info_cliente, estilos['Normal']))
            elementos.append(Spacer(1, 0.2 * inch))
            
            # Itens do pedido
            elementos.append(Paragraph("<b>Itens do Pedido:</b>", estilos['Heading2']))
            
            dados_tabela = [['Produto', 'Loja', 'Quantidade', 'Preço Unit.', 'Subtotal']]
            for item in dados.get('itens', []):
                dados_tabela.append([
                    item.get('nome_produto', 'N/A'),
                    item.get('nome_loja', 'N/A'),
                    str(item.get('quantidade', 0)),
                    f"R$ {item.get('preco', 0):.2f}",
                    f"R$ {item.get('subtotal', 0):.2f}"
                ])
            
            tabela = Table(dados_tabela)
            tabela.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            elementos.append(tabela)
            elementos.append(Spacer(1, 0.2 * inch))
            
            # Total
            total = dados.get('total', 0)
            elementos.append(Paragraph(f"<b>Total: R$ {total:.2f}</b>", estilos['Heading2']))
            
            # Informações de retirada
            elementos.append(Spacer(1, 0.2 * inch))
            info_retirada = f"""
            <b>Informações de Retirada:</b><br/>
            <b>Data:</b> {dados.get('data_retirada', 'N/A')}<br/>
            <b>Hora:</b> {dados.get('hora_retirada', 'N/A')}<br/>
            <b>Observações:</b> {dados.get('observacoes', 'Nenhuma')}
            """
            elementos.append(Paragraph(info_retirada, estilos['Normal']))
            
            # Construir PDF
            doc.build(elementos)
            return True, f"PDF exportado com sucesso: {caminho_saida}"
        
        except ImportError:
            return False, "ReportLab não está instalado. Instale com: pip install reportlab"
        except Exception as e:
            return False, f"Erro ao exportar PDF: {str(e)}"
