import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os
from PIL import Image, ImageDraw
import io

class PDVMotoristaCarona:
    def __init__(self, root):
        self.root = root
        self.root.title("RideShare PDV - Motorista de Carona")
        self.root.geometry("1200x700")
        self.root.configure(bg="#f0f0f0")
        
        # Dados
        self.arquivo_dados = "dados_motorista.json"
        self.dados = self.carregar_dados()
        self.corridas_dia = []
        self.corrida_atual = {}
        
        self.criar_interface()
        self.atualizar_dashboard()
        
    def criar_interface(self):
        """Cria a interface principal"""
        # Menu superior
        menu_frame = ttk.Frame(self.root, style="TFrame")
        menu_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(menu_frame, text="🚗 RideShare PDV", 
                 font=("Arial", 18, "bold")).pack(side=tk.LEFT)
        
        # Abas
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Aba 1: Dashboard
        self.tab_dashboard = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_dashboard, text="📊 Dashboard")
        self.criar_dashboard()
        
        # Aba 2: Nova Corrida
        self.tab_nova_corrida = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_nova_corrida, text="➕ Nova Corrida")
        self.criar_nova_corrida()
        
        # Aba 3: Histórico
        self.tab_historico = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_historico, text="📝 Histórico")
        self.criar_historico()
        
        # Aba 4: Configurações
        self.tab_config = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_config, text="⚙️ Configurações")
        self.criar_configuracoes()
    
    def criar_dashboard(self):
        """Dashboard com resumo do dia"""
        # Frame superior com métricas
        metricas_frame = ttk.LabelFrame(self.tab_dashboard, text="Resumo do Dia", padding=10)
        metricas_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Criar cards de métricas
        self.cards_metricas = {}
        metricas = [
            ("total_corridas", "Total de Corridas", "0"),
            ("total_ganho", "Ganho Total (R$)", "0,00"),
            ("media_avaliacao", "Avaliação Média", "5.0"),
            ("km_percorrido", "KM Percorrido", "0,00")
        ]
        
        for key, label, valor in metricas:
            card = self.criar_card_metrica(metricas_frame, label, valor)
            self.cards_metricas[key] = card
            card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        # Frame de gráfico (corridas por hora)
        graf_frame = ttk.LabelFrame(self.tab_dashboard, text="Corridas por Hora", padding=10)
        graf_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.canvas_grafico = tk.Canvas(graf_frame, bg="white", height=300)
        self.canvas_grafico.pack(fill=tk.BOTH, expand=True)
        
        # Frame inferior com botões
        btn_frame = ttk.Frame(self.tab_dashboard)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(btn_frame, text="🔄 Atualizar", 
                  command=self.atualizar_dashboard).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💾 Exportar Relatório", 
                  command=self.exportar_relatorio).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑️ Limpar Dia", 
                  command=self.limpar_dia).pack(side=tk.LEFT, padx=5)
    
    def criar_card_metrica(self, parent, label, valor):
        """Cria um card de métrica"""
        card = ttk.Frame(parent, relief=tk.RAISED, borderwidth=2)
        
        ttk.Label(card, text=label, font=("Arial", 10)).pack(pady=5)
        self.label_valor = ttk.Label(card, text=valor, 
                                     font=("Arial", 16, "bold"), 
                                     foreground="#27ae60")
        self.label_valor.pack(pady=5)
        
        card.valor_label = self.label_valor
        return card
    
    def criar_nova_corrida(self):
        """Interface para registrar nova corrida"""
        form_frame = ttk.LabelFrame(self.tab_nova_corrida, text="Dados da Corrida", padding=15)
        form_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.form_fields = {}
        
        campos = [
            ("nome_passageiro", "Nome do Passageiro:", "entry"),
            ("telefone", "Telefone:", "entry"),
            ("origem", "Local de Origem:", "entry"),
            ("destino", "Local de Destino:", "entry"),
            ("distancia_km", "Distância (KM):", "entry"),
            ("valor_corrida", "Valor da Corrida (R$):", "entry"),
            ("metodo_pagamento", "Método de Pagamento:", "combo"),
            ("avaliacao", "Avaliação do Passageiro:", "combo"),
            ("observacoes", "Observações:", "text"),
        ]
        
        row = 0
        for field_key, label, field_type in campos:
            ttk.Label(form_frame, text=label, font=("Arial", 10)).grid(
                row=row, column=0, sticky=tk.W, pady=8, padx=10)
            
            if field_type == "entry":
                entry = ttk.Entry(form_frame, width=40)
                entry.grid(row=row, column=1, sticky=tk.EW, pady=8, padx=10)
                self.form_fields[field_key] = entry
            
            elif field_type == "combo":
                if field_key == "metodo_pagamento":
                    opcoes = ["Dinheiro", "Cartão de Crédito", "Cartão de Débito", "PIX", "App"]
                elif field_key == "avaliacao":
                    opcoes = ["⭐", "⭐⭐", "⭐⭐⭐", "⭐⭐⭐⭐", "⭐⭐⭐⭐⭐"]
                
                combo = ttk.Combobox(form_frame, values=opcoes, state="readonly", width=37)
                combo.grid(row=row, column=1, sticky=tk.EW, pady=8, padx=10)
                self.form_fields[field_key] = combo
            
            elif field_type == "text":
                text = tk.Text(form_frame, height=4, width=40)
                text.grid(row=row, column=1, sticky=tk.EW, pady=8, padx=10)
                self.form_fields[field_key] = text
            
            row += 1
        
        # Botões
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=20)
        
        ttk.Button(btn_frame, text="✅ Salvar Corrida", 
                  command=self.salvar_corrida).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="🧹 Limpar Formulário", 
                  command=self.limpar_formulario).pack(side=tk.LEFT, padx=10)
    
    def criar_historico(self):
        """Exibe histórico de corridas"""
        # Frame de filtros
        filtro_frame = ttk.LabelFrame(self.tab_historico, text="Filtros", padding=10)
        filtro_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(filtro_frame, text="Data:").pack(side=tk.LEFT, padx=5)
        self.filtro_data = ttk.Entry(filtro_frame, width=12)
        self.filtro_data.pack(side=tk.LEFT, padx=5)
        self.filtro_data.insert(0, datetime.now().strftime("%d/%m/%Y"))
        
        ttk.Button(filtro_frame, text="🔍 Filtrar", 
                  command=self.atualizar_historico).pack(side=tk.LEFT, padx=5)
        ttk.Button(filtro_frame, text="📥 Importar", 
                  command=self.importar_dados).pack(side=tk.LEFT, padx=5)
        
        # Treeview para historico
        tree_frame = ttk.Frame(self.tab_historico)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        hsb = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
        
        # Treeview
        self.tree_historico = ttk.Treeview(tree_frame,
                                          columns=("Hora", "Passageiro", "Origem", "Destino", 
                                                 "KM", "Valor", "Forma Pag.", "Avaliação"),
                                          yscrollcommand=vsb.set,
                                          xscrollcommand=hsb.set,
                                          height=20)
        
        vsb.config(command=self.tree_historico.yview)
        hsb.config(command=self.tree_historico.xview)
        
        # Definir colunas
        self.tree_historico.column("#0", width=0, stretch=tk.NO)
        self.tree_historico.column("Hora", anchor=tk.CENTER, width=80)
        self.tree_historico.column("Passageiro", anchor=tk.W, width=120)
        self.tree_historico.column("Origem", anchor=tk.W, width=100)
        self.tree_historico.column("Destino", anchor=tk.W, width=100)
        self.tree_historico.column("KM", anchor=tk.CENTER, width=50)
        self.tree_historico.column("Valor", anchor=tk.CENTER, width=80)
        self.tree_historico.column("Forma Pag.", anchor=tk.CENTER, width=100)
        self.tree_historico.column("Avaliação", anchor=tk.CENTER, width=80)
        
        # Headers
        self.tree_historico.heading("#0", text="")
        self.tree_historico.heading("Hora", text="Hora")
        self.tree_historico.heading("Passageiro", text="Passageiro")
        self.tree_historico.heading("Origem", text="Origem")
        self.tree_historico.heading("Destino", text="Destino")
        self.tree_historico.heading("KM", text="KM")
        self.tree_historico.heading("Valor", text="Valor")
        self.tree_historico.heading("Forma Pag.", text="Forma Pag.")
        self.tree_historico.heading("Avaliação", text="Avaliação")
        
        self.tree_historico.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.atualizar_historico()
    
    def criar_configuracoes(self):
        """Configurações do motorista"""
        config_frame = ttk.LabelFrame(self.tab_config, text="Dados do Motorista", padding=15)
        config_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.config_fields = {}
        
        campos_config = [
            ("nome_motorista", "Nome Completo:"),
            ("cpf", "CPF:"),
            ("telefone_motorista", "Telefone:"),
            ("placa_veiculo", "Placa do Veículo:"),
            ("modelo_veiculo", "Modelo do Veículo:"),
            ("valor_km", "Valor por KM (R$):"),
            ("valor_minimo", "Valor Mínimo da Corrida (R$):"),
        ]
        
        row = 0
        for field_key, label in campos_config:
            ttk.Label(config_frame, text=label, font=("Arial", 10)).grid(
                row=row, column=0, sticky=tk.W, pady=8, padx=10)
            
            entry = ttk.Entry(config_frame, width=40)
            entry.grid(row=row, column=1, sticky=tk.EW, pady=8, padx=10)
            
            # Carregar valor se existir
            if field_key in self.dados:
                entry.insert(0, str(self.dados[field_key]))
            
            self.config_fields[field_key] = entry
            row += 1
        
        # Botões
        btn_frame = ttk.Frame(config_frame)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=20)
        
        ttk.Button(btn_frame, text="💾 Salvar Configurações", 
                  command=self.salvar_configuracoes).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="🗑️ Limpar Dados", 
                  command=self.limpar_tudo).pack(side=tk.LEFT, padx=10)
    
    def salvar_corrida(self):
        """Salva uma nova corrida"""
        try:
            corrida = {}
            
            for field_key, widget in self.form_fields.items():
                if isinstance(widget, tk.Text):
                    corrida[field_key] = widget.get("1.0", tk.END).strip()
                else:
                    corrida[field_key] = widget.get()
            
            # Validações
            if not corrida["nome_passageiro"]:
                messagebox.showerror("Erro", "Nome do passageiro obrigatório!")
                return
            
            if not corrida["valor_corrida"]:
                messagebox.showerror("Erro", "Valor da corrida obrigatório!")
                return
            
            try:
                corrida["valor_corrida"] = float(corrida["valor_corrida"].replace(",", "."))
                corrida["distancia_km"] = float(corrida["distancia_km"].replace(",", ".")) if corrida["distancia_km"] else 0
            except:
                messagebox.showerror("Erro", "Valor e distância devem ser números!")
                return
            
            # Adicionar dados automáticos
            corrida["data"] = datetime.now().strftime("%d/%m/%Y")
            corrida["hora"] = datetime.now().strftime("%H:%M:%S")
            corrida["id"] = len(self.dados.get("corridas", [])) + 1
            
            # Salvar no arquivo
            if "corridas" not in self.dados:
                self.dados["corridas"] = []
            
            self.dados["corridas"].append(corrida)
            self.salvar_dados()
            
            messagebox.showinfo("Sucesso", f"Corrida de {corrida['nome_passageiro']} registrada!")
            self.limpar_formulario()
            self.atualizar_dashboard()
            self.atualizar_historico()
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar: {str(e)}")
    
    def limpar_formulario(self):
        """Limpa o formulário"""
        for widget in self.form_fields.values():
            if isinstance(widget, tk.Text):
                widget.delete("1.0", tk.END)
            else:
                widget.delete(0, tk.END)
    
    def atualizar_dashboard(self):
        """Atualiza o dashboard com dados do dia"""
        corridas = self.dados.get("corridas", [])
        hoje = datetime.now().strftime("%d/%m/%Y")
        
        corridas_hoje = [c for c in corridas if c.get("data") == hoje]
        
        total_ganho = sum(c.get("valor_corrida", 0) for c in corridas_hoje)
        total_km = sum(c.get("distancia_km", 0) for c in corridas_hoje)
        
        avaliacoes = [len(c.get("avaliacao", "")) for c in corridas_hoje if c.get("avaliacao")]
        media_avaliacao = sum(avaliacoes) / len(avaliacoes) if avaliacoes else 5.0
        
        # Atualizar cards
        self.cards_metricas["total_corridas"].valor_label.config(
            text=str(len(corridas_hoje)))
        self.cards_metricas["total_ganho"].valor_label.config(
            text=f"R$ {total_ganho:.2f}")
        self.cards_metricas["media_avaliacao"].valor_label.config(
            text=f"{media_avaliacao:.1f} ⭐")
        self.cards_metricas["km_percorrido"].valor_label.config(
            text=f"{total_km:.2f} KM")
        
        # Desenhar gráfico
        self.desenhar_grafico()
    
    def desenhar_grafico(self):
        """Desenha gráfico de corridas por hora"""
        corridas = self.dados.get("corridas", [])
        hoje = datetime.now().strftime("%d/%m/%Y")
        corridas_hoje = [c for c in corridas if c.get("data") == hoje]
        
        # Contar corridas por hora
        horas = {}
        for corrida in corridas_hoje:
            hora = corrida.get("hora", "00:00:00").split(":")[0]
            horas[hora] = horas.get(hora, 0) + 1
        
        # Limpar canvas
        self.canvas_grafico.delete("all")
        
        if not horas:
            self.canvas_grafico.create_text(600, 150, text="Sem dados para hoje",
                                           font=("Arial", 16), fill="#95a5a6")
            return
        
        # Desenhar gráfico de barras
        width = self.canvas_grafico.winfo_width()
        height = self.canvas_grafico.winfo_height()
        
        padding = 40
        max_corridas = max(horas.values()) if horas else 1
        
        hora_list = sorted(horas.keys())
        num_horas = len(hora_list)
        
        bar_width = (width - 2 * padding) / num_horas if num_horas > 0 else 0
        
        for i, hora in enumerate(hora_list):
            x = padding + i * bar_width
            corridas_count = horas[hora]
            bar_height = (corridas_count / max_corridas) * (height - 2 * padding)
            
            # Desenhar barra
            self.canvas_grafico.create_rectangle(
                x + 5, height - padding - bar_height,
                x + bar_width - 5, height - padding,
                fill="#3498db", outline="#2c3e50"
            )
            
            # Desenhar texto
            self.canvas_grafico.create_text(
                x + bar_width / 2, height - padding + 15,
                text=f"{hora}h", font=("Arial", 9)
            )
            
            self.canvas_grafico.create_text(
                x + bar_width / 2, height - padding - bar_height - 15,
                text=str(corridas_count), font=("Arial", 10, "bold")
            )
    
    def atualizar_historico(self):
        """Atualiza a tabela de histórico"""
        # Limpar treeview
        for item in self.tree_historico.get_children():
            self.tree_historico.delete(item)
        
        data_filtro = self.filtro_data.get()
        corridas = self.dados.get("corridas", [])
        
        corridas_filtradas = [c for c in corridas if c.get("data") == data_filtro]
        corridas_filtradas.sort(key=lambda x: x.get("hora", ""), reverse=True)
        
        for corrida in corridas_filtradas:
            self.tree_historico.insert("", "end", values=(
                corrida.get("hora", ""),
                corrida.get("nome_passageiro", ""),
                corrida.get("origem", ""),
                corrida.get("destino", ""),
                f"{corrida.get('distancia_km', 0):.2f}",
                f"R$ {corrida.get('valor_corrida', 0):.2f}",
                corrida.get("metodo_pagamento", ""),
                corrida.get("avaliacao", "")
            ))
    
    def salvar_configuracoes(self):
        """Salva as configurações do motorista"""
        try:
            for field_key, widget in self.config_fields.items():
                self.dados[field_key] = widget.get()
            
            self.salvar_dados()
            messagebox.showinfo("Sucesso", "Configurações salvas com sucesso!")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar: {str(e)}")
    
    def salvar_dados(self):
        """Salva dados no arquivo JSON"""
        with open(self.arquivo_dados, 'w', encoding='utf-8') as f:
            json.dump(self.dados, f, ensure_ascii=False, indent=4)
    
    def carregar_dados(self):
        """Carrega dados do arquivo JSON"""
        if os.path.exists(self.arquivo_dados):
            with open(self.arquivo_dados, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"corridas": []}
    
    def exportar_relatorio(self):
        """Exporta relatório do dia"""
        try:
            corridas = self.dados.get("corridas", [])
            hoje = datetime.now().strftime("%d/%m/%Y")
            corridas_hoje = [c for c in corridas if c.get("data") == hoje]
            
            total_ganho = sum(c.get("valor_corrida", 0) for c in corridas_hoje)
            
            relatorio = f"""
╔══════════════════════════════════════════╗
║       RELATÓRIO DIÁRIO - RIDESHARE      ║
╚══════════════════════════════════════════╝

Data: {hoje}
Motorista: {self.dados.get('nome_motorista', 'N/A')}
Veículo: {self.dados.get('modelo_veiculo', 'N/A')} - {self.dados.get('placa_veiculo', 'N/A')}

╔══════════════════════════════════════════╗
║            RESUMO DO DIA                ║
╚══════════════════════════════════════════╝

Total de Corridas: {len(corridas_hoje)}
Ganho Total: R$ {total_ganho:.2f}

╔══════════════════════════════════════════╗
║           DETALHES DAS CORRIDAS         ║
╚══════════════════════════════════════════╝

"""
            
            for i, corrida in enumerate(corridas_hoje, 1):
                relatorio += f"""
Corrida #{i}
Hora: {corrida.get('hora', '')}
Passageiro: {corrida.get('nome_passageiro', '')}
De: {corrida.get('origem', '')}
Para: {corrida.get('destino', '')}
Distância: {corrida.get('distancia_km', 0):.2f} KM
Valor: R$ {corrida.get('valor_corrida', 0):.2f}
Forma de Pagamento: {corrida.get('metodo_pagamento', '')}
Avaliação: {corrida.get('avaliacao', '')}
{'-'*40}
"""
            
            # Salvar arquivo
            nome_arquivo = f"relatorio_{hoje.replace('/', '-')}.txt"
            with open(nome_arquivo, 'w', encoding='utf-8') as f:
                f.write(relatorio)
            
            messagebox.showinfo("Sucesso", f"Relatório exportado: {nome_arquivo}")
        
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao exportar: {str(e)}")
    
    def importar_dados(self):
        """Importa dados de outro arquivo"""
        messagebox.showinfo("Info", "Coloque um arquivo 'dados_motorista.json' na pasta do aplicativo")
    
    def limpar_dia(self):
        """Limpa as corridas do dia"""
        if messagebox.askyesno("Confirmação", "Deseja limpar todas as corridas de hoje?"):
            hoje = datetime.now().strftime("%d/%m/%Y")
            self.dados["corridas"] = [c for c in self.dados.get("corridas", []) 
                                     if c.get("data") != hoje]
            self.salvar_dados()
            self.atualizar_dashboard()
            self.atualizar_historico()
            messagebox.showinfo("Sucesso", "Corridas de hoje removidas!")
    
    def limpar_tudo(self):
        """Limpa todos os dados"""
        if messagebox.askyesno("Confirmação", 
                              "⚠️ ATENÇÃO! Isso vai deletar TODOS os dados!\nDeseja continuar?"):
            self.dados = {"corridas": []}
            self.salvar_dados()
            self.atualizar_dashboard()
            messagebox.showinfo("Sucesso", "Todos os dados foram deletados!")

if __name__ == "__main__":
    root = tk.Tk()
    app = PDVMotoristaCarona(root)
    root.mainloop()