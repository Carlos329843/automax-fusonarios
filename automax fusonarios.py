import tkinter as tk
from tkinter import ttk, messagebox
import datetime
import random
import re

class Usuario:
    def __init__(self, email, senha, nome=None, tipo="cliente"):
        self.email = email
        self.senha = senha
        self.nome = nome
        self.tipo = tipo
        self.logado = False
        self.pedidos = []
    
    def fazer_login(self, email, senha):
        if email.lower().strip() == self.email.lower() and senha == self.senha:
            self.logado = True
            return True
        return False
    
    def fazer_logout(self):
        self.logado = False
    
    def __str__(self):
        return f"Usuário: {self.nome if self.nome else 'Anônimo'} ({self.email}) - Tipo: {self.tipo}"

class Cliente(Usuario):
    def __init__(self, email, senha, nome=None, endereco=None):
        super().__init__(email, senha, nome, "cliente")
        self.endereco = endereco
        self.carrinho = []
    
    def adicionar_ao_carrinho(self, item):
        self.carrinho.append(item)
    
    def ver_carrinho(self):
        return self.carrinho
    
    def limpar_carrinho(self):
        self.carrinho = []
    
    def fazer_pedido(self, cupom=None):
        if not self.carrinho:
            return None
        
        pedido = Pedido(self, self.carrinho.copy(), cupom)
        self.pedidos.append(pedido)
        self.limpar_carrinho()
        return pedido

class Funcionario(Usuario):
    def __init__(self, email, senha, nome=None, departamento="Vendas", nivel_acesso=1):
        super().__init__(email, senha, nome, "funcionario")
        self.departamento = departamento
        self.nivel_acesso = nivel_acesso  # 1: Básico, 2: Gerente, 3: Administrador
    
    def pode_gerenciar_estoque(self):
        return self.nivel_acesso >= 2
    
    def pode_gerenciar_usuarios(self):
        return self.nivel_acesso >= 3
    
    def pode_ver_relatorios(self):
        return self.nivel_acesso >= 2

class Produto:
    def __init__(self, id, nome, preco, categoria, estoque=10, custo=0, fornecedor=""):
        self.id = id
        self.nome = nome
        self.preco = preco
        self.custo = custo
        self.categoria = categoria
        self.estoque = estoque
        self.fornecedor = fornecedor
        self.data_cadastro = datetime.datetime.now()
        self.ativo = True
    
    def __str__(self):
        return f"{self.nome} - R${self.preco:.2f} (Estoque: {self.estoque})"
    
    def calcular_lucro(self):
        return self.preco - self.custo

class Pedido:
    def __init__(self, cliente, itens, cupom=None):
        self.cliente = cliente
        self.itens = itens
        self.cupom = cupom
        self.data = datetime.datetime.now()
        self.numero = random.randint(1000, 9999)
        self.status = "Processando"
        self.valor_total = self.calcular_total()
    
    def calcular_total(self):
        total = sum(item.preco for item in self.itens)
        if self.cupom:
            total *= (1 - self.cupom.desconto / 100)
        return round(total, 2)
    
    def __str__(self):
        return f"Pedido #{self.numero} - Total: R${self.valor_total:.2f} - Status: {self.status}"

class Cupom:
    def __init__(self, codigo, desconto, valido_ate, criado_por="Sistema", uso_maximo=100):
        self.codigo = codigo
        self.desconto = desconto
        self.valido_ate = valido_ate
        self.criado_por = criado_por
        self.uso_maximo = uso_maximo
        self.usos = 0
    
    def esta_valido(self):
        return datetime.datetime.now() <= self.valido_ate and self.usos < self.uso_maximo
    
    def usar_cupom(self):
        if self.esta_valido():
            self.usos += 1
            return True
        return False

class SistemaAtomax:
    def __init__(self):
        self.usuarios = []
        self.produtos = []
        self.cupons = []
        self.usuario_atual = None
        self.pedidos_todos = []
        self.inicializar_dados()
    
    def inicializar_dados(self):
        # Produtos iniciais
        self.produtos = [
            Produto(1, "Notebook Atomax Pro", 2500.00, "Eletrônicos", 15, 1800.00, "TecnoFornecedor"),
            Produto(2, "Mouse Gamer", 150.00, "Periféricos", 30, 80.00, "Periféricos Ltda"),
            Produto(3, "Teclado Mecânico", 300.00, "Periféricos", 20, 150.00, "Periféricos Ltda"),
            Produto(4, "Monitor 24''", 800.00, "Eletrônicos", 10, 500.00, "TecnoFornecedor"),
            Produto(5, "Headphone Bluetooth", 200.00, "Áudio", 25, 100.00, "AudioTech"),
            Produto(6, "Tablet Atomax", 1200.00, "Eletrônicos", 8, 800.00, "TecnoFornecedor"),
            Produto(7, "Webcam HD", 180.00, "Periféricos", 40, 90.00, "Periféricos Ltda"),
            Produto(8, "SSD 1TB", 400.00, "Componentes", 50, 200.00, "StorageTech")
        ]
        
        # Cupons iniciais
        data_validade = datetime.datetime.now() + datetime.timedelta(days=30)
        self.cupons = [
            Cupom("ATOMAX10", 10, data_validade, "Sistema", 100),
            Cupom("PRIMEIRACOMPRA", 15, data_validade, "Sistema", 50)
        ]
        
        # Funcionários iniciais
        self.usuarios.append(Funcionario("admin@atomax.com", "Admin123!", "Administrador", "TI", 3))
        self.usuarios.append(Funcionario("gerente@atomax.com", "Gerente123!", "Gerente Vendas", "Vendas", 2))
        self.usuarios.append(Funcionario("vendedor@atomax.com", "Vendedor123!", "Vendedor", "Vendas", 1))
        
        self.gerar_cupom_visita()
    
    def validar_email(self, email):
        if not email or '@' not in email or '.' not in email:
            return False
        
        padrao_email = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(padrao_email, email) is not None
    
    def validar_senha(self, senha):
        if len(senha) < 8:
            return False, "A senha deve ter pelo menos 8 caracteres"
        
        caracteres_especiais = set('@!#')
        if not any(caracter in senha for caracter in caracteres_especiais):
            return False, "A senha deve conter pelo menos um destes símbolos: @, !, #"
        
        return True, "Senha válida"
    
    def cadastrar_usuario(self, email, senha, nome=None, endereco=None, tipo="cliente", departamento="", nivel_acesso=1):
        if not email or not email.strip():
            return False, "Email é obrigatório"
        
        email = email.strip().lower()
        
        if not self.validar_email(email):
            return False, "Formato de email inválido. Exemplo: usuario@exemplo.com"
        
        senha_valida, mensagem_senha = self.validar_senha(senha)
        if not senha_valida:
            return False, mensagem_senha
        
        for usuario in self.usuarios:
            if usuario.email.lower() == email:
                return False, "Email já cadastrado."
        
        if tipo == "funcionario":
            novo_usuario = Funcionario(email, senha, nome, departamento, nivel_acesso)
        else:
            novo_usuario = Cliente(email, senha, nome, endereco)
        
        self.usuarios.append(novo_usuario)
        return True, f"{'Funcionário' if tipo == 'funcionario' else 'Cliente'} cadastrado com sucesso!"
    
    def fazer_login(self, email, senha):
        if not email or not senha:
            return False, "Email e senha são obrigatórios"
        
        email = email.strip().lower()
        
        for usuario in self.usuarios:
            if usuario.fazer_login(email, senha):
                self.usuario_atual = usuario
                tipo = "Funcionário" if usuario.tipo == "funcionario" else "Cliente"
                return True, f"Bem-vindo, {usuario.nome if usuario.nome else tipo}!"
        
        return False, "Email ou senha incorretos."
    
    def entrar_sem_conta(self):
        temp_email = f"anonimo_{random.randint(1000, 9999)}@temp.com"
        self.usuario_atual = Cliente(temp_email, "temp", "Cliente Anônimo")
        return "Entrando como visitante..."
    
    def buscar_produtos(self, termo_busca=None, categoria=None):
        resultados = []
        for produto in self.produtos:
            if not produto.ativo:
                continue
            if termo_busca and termo_busca.lower() not in produto.nome.lower():
                continue
            if categoria and categoria.lower() != produto.categoria.lower():
                continue
            resultados.append(produto)
        return resultados
    
    def aplicar_cupom(self, codigo_cupom):
        if not codigo_cupom:
            return None
            
        for cupom in self.cupons:
            if cupom.codigo.upper() == codigo_cupom.upper() and cupom.esta_valido():
                if cupom.usar_cupom():
                    return cupom
        return None
    
    def gerar_cupom_visita(self):
        codigo = "VISITA30"
        desconto = 30
        valido_ate = datetime.datetime.now() + datetime.timedelta(days=7)
        
        for cupom in self.cupons:
            if cupom.codigo == codigo:
                cupom.valido_ate = valido_ate
                return cupom
        
        novo_cupom = Cupom(codigo, desconto, valido_ate, "Sistema", 1000)
        self.cupons.append(novo_cupom)
        return novo_cupom
    
    def processar_pagamento(self, pedido):
        if random.random() < 0.8:
            pedido.status = "Pago - Em preparação"
            self.pedidos_todos.append(pedido)
            return True, "Pagamento aprovado! Pedido confirmado."
        else:
            pedido.status = "Pagamento recusado"
            return False, "Erro: Pagamento recusado. Tente novamente."
    
    # FUNÇÕES PARA FUNCIONÁRIOS
    def adicionar_produto(self, nome, preco, categoria, estoque, custo=0, fornecedor=""):
        novo_id = max([p.id for p in self.produtos], default=0) + 1
        novo_produto = Produto(novo_id, nome, preco, categoria, estoque, custo, fornecedor)
        self.produtos.append(novo_produto)
        return True, f"Produto '{nome}' adicionado com sucesso! ID: {novo_id}"
    
    def atualizar_estoque(self, produto_id, nova_quantidade):
        produto = next((p for p in self.produtos if p.id == produto_id), None)
        if produto:
            produto.estoque = nova_quantidade
            return True, f"Estoque do produto '{produto.nome}' atualizado para {nova_quantidade}"
        return False, "Produto não encontrado"
    
    def desativar_produto(self, produto_id):
        produto = next((p for p in self.produtos if p.id == produto_id), None)
        if produto:
            produto.ativo = False
            return True, f"Produto '{produto.nome}' desativado"
        return False, "Produto não encontrado"
    
    def criar_cupom(self, codigo, desconto, dias_validade, uso_maximo=100, criado_por="Funcionário"):
        valido_ate = datetime.datetime.now() + datetime.timedelta(days=dias_validade)
        
        for cupom in self.cupons:
            if cupom.codigo.upper() == codigo.upper():
                return False, "Código de cupom já existe"
        
        novo_cupom = Cupom(codigo.upper(), desconto, valido_ate, criado_por, uso_maximo)
        self.cupons.append(novo_cupom)
        return True, f"Cupom '{codigo}' criado com sucesso!"
    
    def obter_relatorio_vendas(self, dias=30):
        data_limite = datetime.datetime.now() - datetime.timedelta(days=dias)
        pedidos_periodo = [p for p in self.pedidos_todos if p.data >= data_limite]
        
        total_vendas = sum(p.valor_total for p in pedidos_periodo)
        total_pedidos = len(pedidos_periodo)
        produtos_vendidos = {}
        
        for pedido in pedidos_periodo:
            for item in pedido.itens:
                if item.nome in produtos_vendidos:
                    produtos_vendidos[item.nome] += 1
                else:
                    produtos_vendidos[item.nome] = 1
        
        produto_mais_vendido = max(produtos_vendidos.items(), key=lambda x: x[1]) if produtos_vendidos else ("Nenhum", 0)
        
        return {
            'periodo_dias': dias,
            'total_vendas': total_vendas,
            'total_pedidos': total_pedidos,
            'produto_mais_vendido': produto_mais_vendido,
            'pedidos': pedidos_periodo
        }
    
    def obter_analise_estoque(self):
        produtos_baixo_estoque = [p for p in self.produtos if p.estoque < 10 and p.ativo]
        produtos_sem_estoque = [p for p in self.produtos if p.estoque == 0 and p.ativo]
        valor_total_estoque = sum(p.preco * p.estoque for p in self.produtos if p.ativo)
        
        return {
            'produtos_baixo_estoque': produtos_baixo_estoque,
            'produtos_sem_estoque': produtos_sem_estoque,
            'valor_total_estoque': valor_total_estoque,
            'total_produtos_ativos': len([p for p in self.produtos if p.ativo])
        }

class AtomaxApp:
    def __init__(self, root):
        self.root = root
        self.sistema = SistemaAtomax()
        self.setup_ui()
    
    def setup_ui(self):
        self.root.title("Atomax - Sistema de E-commerce")
        self.root.geometry("1200x800")
        self.root.configure(bg='black')
        
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        self.style.configure('TFrame', background='black')
        self.style.configure('TLabel', background='black', foreground='white', font=('Arial', 10))
        self.style.configure('Title.TLabel', background='black', foreground='gold', font=('Arial', 16, 'bold'))
        self.style.configure('TButton', background='gold', foreground='black', font=('Arial', 10))
        self.style.map('TButton', background=[('active', '#FFD700')])
        self.style.configure('TEntry', font=('Arial', 10))
        self.style.configure('Treeview', background='white', fieldbackground='white', font=('Arial', 9))
        self.style.configure('Treeview.Heading', background='gold', foreground='black', font=('Arial', 10, 'bold'))
        
        self.create_main_frame()
    
    def clear_frame(self):
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def create_main_frame(self):
        self.clear_frame()
        
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        title_label = ttk.Label(main_frame, text="⚛️ AUTOMAX - SISTEMA", style='Title.TLabel')
        title_label.pack(pady=20)
        
        # Frame para informações do usuário
        info_frame = ttk.Frame(main_frame)
        info_frame.pack(pady=10)
        
        self.status_label = ttk.Label(info_frame, text="Usuário: Não logado", font=('Arial', 12, 'bold'))
        self.status_label.pack()
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=30)
        
        # Botões básicos para todos
        buttons_basicos = [
            ("📝 Fazer Cadastro", self.show_cadastro),
            ("🔐 Fazer Login", self.show_login),
            ("🛍️ Entrar sem Conta", self.entrar_sem_conta),
            ("📚 Ver Catálogo", self.show_catalogo),
            ("🔍 Buscar Produtos", self.show_busca),
            ("🛒 Ver Carrinho", self.show_carrinho),
        ]
        
        for text, command in buttons_basicos:
            btn = ttk.Button(button_frame, text=text, command=command, width=20)
            btn.pack(pady=2)
        
        # Separador para funções de funcionário
        ttk.Label(button_frame, text="─"*50).pack(pady=10)
        ttk.Label(button_frame, text="ÁREA DO FUNCIONÁRIO", foreground='gold').pack(pady=5)
        
        # Botões para funcionários
        buttons_funcionario = [
            ("📦 Gerenciar Estoque", self.show_gerenciar_estoque),
            ("📊 Relatório de Vendas", self.show_relatorio_vendas),
            ("🎫 Criar Cupom", self.show_criar_cupom),
            ("👥 Gerenciar Usuários", self.show_gerenciar_usuarios),
            ("📈 Análise de Estoque", self.show_analise_estoque),
            ("📦 Todos os Pedidos", self.show_todos_pedidos),
        ]
        
        for text, command in buttons_funcionario:
            btn = ttk.Button(button_frame, text=text, command=command, width=20)
            btn.pack(pady=2)
        
        self.update_status()
    
    def update_status(self):
        if self.sistema.usuario_atual:
            usuario = self.sistema.usuario_atual
            if hasattr(usuario, 'email') and 'temp.com' in usuario.email:
                status_text = "Usuário: Visitante"
            else:
                nome = usuario.nome if usuario.nome else usuario.email.split('@')[0]
                tipo = "Funcionário" if usuario.tipo == "funcionario" else "Cliente"
                if usuario.tipo == "funcionario":
                    nivel = ["Básico", "Gerente", "Administrador"][usuario.nivel_acesso - 1]
                    status_text = f"Usuário: {nome} ({tipo} - {nivel})"
                else:
                    status_text = f"Usuário: {nome} ({tipo})"
        else:
            status_text = "Usuário: Não logado"
        self.status_label.config(text=status_text)
    
    def verificar_acesso_funcionario(self, nivel_minimo=1):
        if not self.sistema.usuario_atual or self.sistema.usuario_atual.tipo != "funcionario":
            messagebox.showwarning("Acesso Negado", "Esta função é restrita para funcionários!")
            return False
        
        funcionario = self.sistema.usuario_atual
        if funcionario.nivel_acesso < nivel_minimo:
            messagebox.showwarning("Acesso Negado", f"Seu nível de acesso ({funcionario.nivel_acesso}) é insuficiente!")
            return False
        
        return True

    def toggle_senha_visibilidade(self, entry, button):
        if entry.cget('show') == '*':
            entry.config(show='')
            button.config(text='🙈')
        else:
            entry.config(show='*')
            button.config(text='👁️')
    
    def gerar_cupom_visita(self):
        cupom = self.sistema.gerar_cupom_visita()
        valido_ate = cupom.valido_ate.strftime("%d/%m/%Y")
        
        mensagem = f"""🎫 CUPOM DE VISITA GERADO!

Código: {cupom.codigo}
Desconto: {cupom.desconto}% OFF
Válido até: {valido_ate}

Use este código no carrinho de compras
para aproveitar seu desconto especial!"""
        
        messagebox.showinfo("Cupom de Visita", mensagem)
    
    def show_cadastro(self):
        self.clear_frame()
        
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        ttk.Label(main_frame, text="📝 CADASTRO DE USUÁRIO", style='Title.TLabel').pack(pady=20)
        
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(pady=20)
        
        ttk.Label(form_frame, text="Nome:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        nome_entry = ttk.Entry(form_frame, width=30)
        nome_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="Email:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        email_entry = ttk.Entry(form_frame, width=30)
        email_entry.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="Senha:").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        
        senha_frame = ttk.Frame(form_frame)
        senha_frame.grid(row=2, column=1, padx=5, pady=5, sticky='ew')
        
        senha_entry = ttk.Entry(senha_frame, width=25, show='*')
        senha_entry.pack(side='left')
        
        senha_button = ttk.Button(senha_frame, text='👁️', width=3,
                                command=lambda: self.toggle_senha_visibilidade(senha_entry, senha_button))
        senha_button.pack(side='left', padx=5)
        
        ttk.Label(form_frame, text="Endereço:").grid(row=3, column=0, padx=5, pady=5, sticky='e')
        endereco_entry = ttk.Entry(form_frame, width=30)
        endereco_entry.grid(row=3, column=1, padx=5, pady=5)
        
        requisitos_senha = ttk.Label(form_frame, 
                                   text="⚠️ A senha deve ter no mínimo 8 caracteres e conter @, ! ou #",
                                   foreground='yellow',
                                   font=('Arial', 8))
        requisitos_senha.grid(row=4, column=0, columnspan=2, pady=5)
        
        requisitos_email = ttk.Label(form_frame, 
                                   text="📧 Formato de email válido: usuario@exemplo.com",
                                   foreground='lightblue',
                                   font=('Arial', 8))
        requisitos_email.grid(row=5, column=0, columnspan=2, pady=2)
        
        def cadastrar():
            email = email_entry.get()
            senha = senha_entry.get()
            
            if not email or not senha:
                messagebox.showwarning("Campos obrigatórios", "Email e senha são obrigatórios!")
                return
            
            success, message = self.sistema.cadastrar_usuario(
                email,
                senha,
                nome_entry.get(),
                endereco_entry.get()
            )
            
            messagebox.showinfo("Cadastro", message)
            if success:
                self.sistema.fazer_login(email, senha)
                self.gerar_cupom_visita()
                self.create_main_frame()
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="Cadastrar", command=cadastrar).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Voltar", command=self.create_main_frame).pack(side='left', padx=5)
    
    def show_login(self):
        self.clear_frame()
        
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        ttk.Label(main_frame, text="🔐 LOGIN", style='Title.TLabel').pack(pady=20)
        
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(pady=20)
        
        ttk.Label(form_frame, text="Email:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        email_entry = ttk.Entry(form_frame, width=30)
        email_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="Senha:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        
        senha_frame = ttk.Frame(form_frame)
        senha_frame.grid(row=1, column=1, padx=5, pady=5, sticky='ew')
        
        senha_entry = ttk.Entry(senha_frame, width=25, show='*')
        senha_entry.pack(side='left')
        
        senha_button = ttk.Button(senha_frame, text='👁️', width=3,
                                command=lambda: self.toggle_senha_visibilidade(senha_entry, senha_button))
        senha_button.pack(side='left', padx=5)
        
        def login():
            email = email_entry.get()
            senha = senha_entry.get()
            
            if not email or not senha:
                messagebox.showwarning("Campos obrigatórios", "Digite email e senha!")
                return
            
            success, message = self.sistema.fazer_login(email, senha)
            messagebox.showinfo("Login", message)
            if success:
                self.create_main_frame()
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="Login", command=login).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Voltar", command=self.create_main_frame).pack(side='left', padx=5)
    
    def entrar_sem_conta(self):
        message = self.sistema.entrar_sem_conta()
        messagebox.showinfo("Modo Visitante", message)
        self.gerar_cupom_visita()
        self.update_status()
    
    def show_catalogo(self):
        self.clear_frame()
        
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        ttk.Label(main_frame, text="📚 CATÁLOGO DE PRODUTOS", style='Title.TLabel').pack(pady=20)
        
        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill='both', expand=True, pady=10)
        
        columns = ('ID', 'Nome', 'Preço', 'Categoria', 'Estoque')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        for produto in self.sistema.produtos:
            if produto.ativo:
                tree.insert('', 'end', values=(
                    produto.id, produto.nome, f"R$ {produto.preco:.2f}", 
                    produto.categoria, produto.estoque
                ))
        
        tree.pack(side='left', fill='both', expand=True)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=10)
        
        def adicionar_carrinho():
            selected = tree.focus()
            if selected:
                item = tree.item(selected)
                valores = item['values']
                
                if valores:  # Verifica se há valores
                    produto_id = valores[0]  # CORREÇÃO: Pega o ID da primeira coluna
                    
                    # Busca o produto correto pelo ID
                    produto = next((p for p in self.sistema.produtos if p.id == produto_id), None)
                    if produto:
                        if self.sistema.usuario_atual:
                            self.sistema.usuario_atual.adicionar_ao_carrinho(produto)
                            messagebox.showinfo("Carrinho", f"'{produto.nome}' adicionado ao carrinho!")
                        else:
                            messagebox.showwarning("Erro", "Faça login primeiro!")
                    else:
                        messagebox.showwarning("Erro", "Produto não encontrado!")
        
        ttk.Button(button_frame, text="➕ Adicionar ao Carrinho", command=adicionar_carrinho).pack(side='left', padx=5)
        ttk.Button(button_frame, text="🎫 Cupom de Visita", command=self.gerar_cupom_visita).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Voltar", command=self.create_main_frame).pack(side='left', padx=5)
    
    def show_busca(self):
        self.clear_frame()
        
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        ttk.Label(main_frame, text="🔍 BUSCAR PRODUTOS", style='Title.TLabel').pack(pady=20)
        
        search_frame = ttk.Frame(main_frame)
        search_frame.pack(pady=10)
        
        ttk.Label(search_frame, text="Termo de busca:").pack(side='left', padx=5)
        search_entry = ttk.Entry(search_frame, width=30)
        search_entry.pack(side='left', padx=5)
        
        result_tree = ttk.Treeview(main_frame, columns=('ID', 'Nome', 'Preço', 'Categoria'), show='headings', height=10)
        for col in ('ID', 'Nome', 'Preço', 'Categoria'):
            result_tree.heading(col, text=col)
            result_tree.column(col, width=120)
        result_tree.pack(pady=10, fill='both', expand=True)
        
        def buscar():
            termo = search_entry.get()
            resultados = self.sistema.buscar_produtos(termo_busca=termo)
            
            for item in result_tree.get_children():
                result_tree.delete(item)
            
            for produto in resultados:
                result_tree.insert('', 'end', values=(
                    produto.id, produto.nome, f"R$ {produto.preco:.2f}", produto.categoria
                ))
        
        def adicionar_carrinho_busca():
            selected = result_tree.focus()
            if selected:
                item = result_tree.item(selected)
                valores = item['values']
                
                if valores:  # Verifica se há valores
                    produto_id = valores[0]  # Pega o ID da primeira coluna
                    
                    # Busca o produto correto pelo ID
                    produto = next((p for p in self.sistema.produtos if p.id == produto_id), None)
                    if produto:
                        if self.sistema.usuario_atual:
                            self.sistema.usuario_atual.adicionar_ao_carrinho(produto)
                            messagebox.showinfo("Carrinho", f"'{produto.nome}' adicionado ao carrinho!")
                        else:
                            messagebox.showwarning("Erro", "Faça login primeiro!")
                    else:
                        messagebox.showwarning("Erro", "Produto não encontrado!")
        
        ttk.Button(search_frame, text="Buscar", command=buscar).pack(side='left', padx=5)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="➕ Adicionar ao Carrinho", command=adicionar_carrinho_busca).pack(side='left', padx=5)
        ttk.Button(button_frame, text="🎫 Cupom de Visita", command=self.gerar_cupom_visita).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Voltar", command=self.create_main_frame).pack(side='left', padx=5)
    
    def show_carrinho(self):
        if not self.sistema.usuario_atual:
            messagebox.showwarning("Erro", "Faça login primeiro!")
            return
        
        self.clear_frame()
        
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        ttk.Label(main_frame, text="🛒 CARRINHO DE COMPRAS", style='Title.TLabel').pack(pady=20)
        
        carrinho = self.sistema.usuario_atual.ver_carrinho()
        
        if not carrinho:
            ttk.Label(main_frame, text="Carrinho vazio").pack(pady=20)
        else:
            tree_frame = ttk.Frame(main_frame)
            tree_frame.pack(fill='both', expand=True, pady=10)
            
            tree = ttk.Treeview(tree_frame, columns=('Nome', 'Preço'), show='headings', height=10)
            tree.heading('Nome', text='Nome')
            tree.heading('Preço', text='Preço')
            tree.column('Nome', width=300)
            tree.column('Preço', width=100)
            
            total = 0
            for item in carrinho:
                tree.insert('', 'end', values=(item.nome, f"R$ {item.preco:.2f}"))
                total += item.preco
            
            tree.pack(side='left', fill='both', expand=True)
            
            scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            scrollbar.pack(side='right', fill='y')
            
            total_label = ttk.Label(main_frame, text=f"Total: R$ {total:.2f}", font=('Arial', 12, 'bold'))
            total_label.pack(pady=10)
        
        cupom_frame = ttk.Frame(main_frame)
        cupom_frame.pack(pady=10)
        
        ttk.Label(cupom_frame, text="Cupom de desconto:").pack(side='left', padx=5)
        cupom_entry = ttk.Entry(cupom_frame, width=15)
        cupom_entry.pack(side='left', padx=5)
        
        cupom_status = ttk.Label(main_frame, text="")
        cupom_status.pack()
        
        def aplicar_cupom():
            codigo_cupom = cupom_entry.get().strip()
            if not codigo_cupom:
                cupom_status.config(text="Digite um código de cupom")
                return
                
            cupom = self.sistema.aplicar_cupom(codigo_cupom)
            if cupom:
                total_com_desconto = total * (1 - cupom.desconto / 100)
                total_label.config(text=f"Total: R$ {total:.2f} → R$ {total_com_desconto:.2f} (Desconto: {cupom.desconto}%)")
                cupom_status.config(text=f"✅ Cupom '{cupom.codigo}' aplicado! Desconto de {cupom.desconto}%")
            else:
                cupom_status.config(text="❌ Cupom inválido ou expirado")
        
        ttk.Button(cupom_frame, text="Aplicar Cupom", command=aplicar_cupom).pack(side='left', padx=5)
        
        ttk.Button(cupom_frame, text="🎫 Obter Cupom de Visita", command=self.gerar_cupom_visita).pack(side='left', padx=10)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)
        
        def finalizar_compra():
            if not carrinho:
                messagebox.showwarning("Erro", "Carrinho vazio!")
                return
            
            codigo_cupom = cupom_entry.get().strip()
            cupom = self.sistema.aplicar_cupom(codigo_cupom) if codigo_cupom else None
            
            pedido = self.sistema.usuario_atual.fazer_pedido(cupom)
            
            success, message = self.sistema.processar_pagamento(pedido)
            messagebox.showinfo("Pagamento", message)
            
            if success:
                self.create_main_frame()
        
        ttk.Button(button_frame, text="💳 Finalizar Compra", command=finalizar_compra).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Voltar", command=self.create_main_frame).pack(side='left', padx=5)
    
    def show_pedidos(self):
        if not self.sistema.usuario_atual:
            messagebox.showwarning("Erro", "Faça login primeiro!")
            return
        
        self.clear_frame()
        
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        ttk.Label(main_frame, text="📦 MEUS PEDIDOS", style='Title.TLabel').pack(pady=20)
        
        pedidos = self.sistema.usuario_atual.pedidos
        
        if not pedidos:
            ttk.Label(main_frame, text="Nenhum pedido realizado").pack(pady=20)
        else:
            tree_frame = ttk.Frame(main_frame)
            tree_frame.pack(fill='both', expand=True, pady=10)
            
            tree = ttk.Treeview(tree_frame, columns=('Número', 'Data', 'Total', 'Status', 'Cupom'), show='headings', height=10)
            for col in ('Número', 'Data', 'Total', 'Status', 'Cupom'):
                tree.heading(col, text=col)
                tree.column(col, width=100)
            
            for pedido in pedidos:
                cupom_info = pedido.cupom.codigo if pedido.cupom else "Nenhum"
                tree.insert('', 'end', values=(
                    pedido.numero,
                    pedido.data.strftime("%d/%m/%Y %H:%M"),
                    f"R$ {pedido.valor_total:.2f}",
                    pedido.status,
                    cupom_info
                ))
            
            tree.pack(side='left', fill='both', expand=True)
            
            scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            scrollbar.pack(side='right', fill='y')
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="🎫 Cupom de Visita", command=self.gerar_cupom_visita).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Voltar", command=self.create_main_frame).pack(side='left', padx=5)

    # FUNÇÕES PARA FUNCIONÁRIOS (já implementadas acima)
    def show_gerenciar_estoque(self):
        if not self.verificar_acesso_funcionario(2):
            return
        
        self.clear_frame()
        
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        ttk.Label(main_frame, text="📦 GERENCIAR ESTOQUE", style='Title.TLabel').pack(pady=20)
        
        # Treeview para produtos
        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill='both', expand=True, pady=10)
        
        columns = ('ID', 'Nome', 'Preço', 'Custo', 'Categoria', 'Estoque', 'Fornecedor', 'Status')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=12)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        for produto in self.sistema.produtos:
            status = "Ativo" if produto.ativo else "Inativo"
            tree.insert('', 'end', values=(
                produto.id, produto.nome, f"R$ {produto.preco:.2f}", f"R$ {produto.custo:.2f}",
                produto.categoria, produto.estoque, produto.fornecedor, status
            ))
        
        tree.pack(side='left', fill='both', expand=True)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
        
        # Frame para controles
        controle_frame = ttk.Frame(main_frame)
        controle_frame.pack(pady=10)
        
        # Adicionar produto
        ttk.Label(controle_frame, text="Adicionar Produto:", font=('Arial', 10, 'bold')).grid(row=0, column=0, columnspan=4, pady=5)
        
        ttk.Label(controle_frame, text="Nome:").grid(row=1, column=0, padx=2, pady=2)
        nome_entry = ttk.Entry(controle_frame, width=15)
        nome_entry.grid(row=1, column=1, padx=2, pady=2)
        
        ttk.Label(controle_frame, text="Preço:").grid(row=1, column=2, padx=2, pady=2)
        preco_entry = ttk.Entry(controle_frame, width=10)
        preco_entry.grid(row=1, column=3, padx=2, pady=2)
        
        ttk.Label(controle_frame, text="Categoria:").grid(row=2, column=0, padx=2, pady=2)
        categoria_entry = ttk.Entry(controle_frame, width=15)
        categoria_entry.grid(row=2, column=1, padx=2, pady=2)
        
        ttk.Label(controle_frame, text="Estoque:").grid(row=2, column=2, padx=2, pady=2)
        estoque_entry = ttk.Entry(controle_frame, width=10)
        estoque_entry.grid(row=2, column=3, padx=2, pady=2)
        
        def adicionar_produto():
            try:
                nome = nome_entry.get()
                preco = float(preco_entry.get())
                categoria = categoria_entry.get()
                estoque = int(estoque_entry.get())
                
                success, message = self.sistema.adicionar_produto(nome, preco, categoria, estoque)
                messagebox.showinfo("Produto", message)
                if success:
                    self.show_gerenciar_estoque()
            except ValueError:
                messagebox.showerror("Erro", "Preço e estoque devem ser números válidos!")
        
        ttk.Button(controle_frame, text="➕ Adicionar", command=adicionar_produto).grid(row=3, column=0, columnspan=4, pady=5)
        
        # Atualizar estoque
        ttk.Label(controle_frame, text="Atualizar Estoque:", font=('Arial', 10, 'bold')).grid(row=4, column=0, columnspan=4, pady=5)
        
        ttk.Label(controle_frame, text="ID Produto:").grid(row=5, column=0, padx=2, pady=2)
        id_entry = ttk.Entry(controle_frame, width=10)
        id_entry.grid(row=5, column=1, padx=2, pady=2)
        
        ttk.Label(controle_frame, text="Novo Estoque:").grid(row=5, column=2, padx=2, pady=2)
        novo_estoque_entry = ttk.Entry(controle_frame, width=10)
        novo_estoque_entry.grid(row=5, column=3, padx=2, pady=2)
        
        def atualizar_estoque():
            try:
                produto_id = int(id_entry.get())
                novo_estoque = int(novo_estoque_entry.get())
                
                success, message = self.sistema.atualizar_estoque(produto_id, novo_estoque)
                messagebox.showinfo("Estoque", message)
                if success:
                    self.show_gerenciar_estoque()
            except ValueError:
                messagebox.showerror("Erro", "ID e estoque devem ser números inteiros!")
        
        ttk.Button(controle_frame, text="🔄 Atualizar", command=atualizar_estoque).grid(row=6, column=0, columnspan=4, pady=5)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="Voltar", command=self.create_main_frame).pack(side='left', padx=5)
    
    def show_relatorio_vendas(self):
        if not self.verificar_acesso_funcionario(2):
            return
        
        self.clear_frame()
        
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        ttk.Label(main_frame, text="📊 RELATÓRIO DE VENDAS", style='Title.TLabel').pack(pady=20)
        
        # Controles de período
        periodo_frame = ttk.Frame(main_frame)
        periodo_frame.pack(pady=10)
        
        ttk.Label(periodo_frame, text="Período (dias):").pack(side='left', padx=5)
        periodo_var = tk.StringVar(value="30")
        periodo_entry = ttk.Entry(periodo_frame, textvariable=periodo_var, width=10)
        periodo_entry.pack(side='left', padx=5)
        
        def gerar_relatorio():
            try:
                dias = int(periodo_var.get())
                relatorio = self.sistema.obter_relatorio_vendas(dias)
                
                # Limpar frame de resultados
                for widget in resultado_frame.winfo_children():
                    widget.destroy()
                
                # Exibir resultados
                ttk.Label(resultado_frame, text=f"RELATÓRIO - ÚLTIMOS {dias} DIAS", 
                         font=('Arial', 12, 'bold')).pack(pady=5)
                
                ttk.Label(resultado_frame, text=f"Total de Vendas: R$ {relatorio['total_vendas']:.2f}",
                         font=('Arial', 10)).pack(pady=2)
                
                ttk.Label(resultado_frame, text=f"Total de Pedidos: {relatorio['total_pedidos']}",
                         font=('Arial', 10)).pack(pady=2)
                
                ttk.Label(resultado_frame, text=f"Produto Mais Vendido: {relatorio['produto_mais_vendido'][0]} ({relatorio['produto_mais_vendido'][1]} unidades)",
                         font=('Arial', 10)).pack(pady=2)
                
                # Lista de pedidos
                if relatorio['pedidos']:
                    ttk.Label(resultado_frame, text="ÚLTIMOS PEDIDOS:", font=('Arial', 10, 'bold')).pack(pady=10)
                    
                    pedidos_tree = ttk.Treeview(resultado_frame, columns=('Número', 'Cliente', 'Total', 'Data', 'Status'), 
                                              show='headings', height=6)
                    for col in ('Número', 'Cliente', 'Total', 'Data', 'Status'):
                        pedidos_tree.heading(col, text=col)
                        pedidos_tree.column(col, width=100)
                    
                    for pedido in relatorio['pedidos'][-10:]:  # Últimos 10 pedidos
                        cliente_nome = pedido.cliente.nome if pedido.cliente.nome else pedido.cliente.email
                        pedidos_tree.insert('', 'end', values=(
                            pedido.numero,
                            cliente_nome,
                            f"R$ {pedido.valor_total:.2f}",
                            pedido.data.strftime("%d/%m/%Y"),
                            pedido.status
                        ))
                    
                    pedidos_tree.pack(pady=5)
                
            except ValueError:
                messagebox.showerror("Erro", "Digite um número válido de dias!")
        
        ttk.Button(periodo_frame, text="Gerar Relatório", command=gerar_relatorio).pack(side='left', padx=10)
        
        resultado_frame = ttk.Frame(main_frame)
        resultado_frame.pack(fill='both', expand=True, pady=10)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="Voltar", command=self.create_main_frame).pack(side='left', padx=5)
    
    def show_criar_cupom(self):
        if not self.verificar_acesso_funcionario(2):
            return
        
        self.clear_frame()
        
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        ttk.Label(main_frame, text="🎫 CRIAR CUPOM DE DESCONTO", style='Title.TLabel').pack(pady=20)
        
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(pady=20)
        
        ttk.Label(form_frame, text="Código do Cupom:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        codigo_entry = ttk.Entry(form_frame, width=20)
        codigo_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="Desconto (%):").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        desconto_entry = ttk.Entry(form_frame, width=20)
        desconto_entry.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="Validade (dias):").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        validade_entry = ttk.Entry(form_frame, width=20)
        validade_entry.grid(row=2, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="Usos Máximos:").grid(row=3, column=0, padx=5, pady=5, sticky='e')
        usos_entry = ttk.Entry(form_frame, width=20)
        usos_entry.insert(0, "100")
        usos_entry.grid(row=3, column=1, padx=5, pady=5)
        
        def criar_cupom():
            try:
                codigo = codigo_entry.get().strip()
                desconto = float(desconto_entry.get())
                validade = int(validade_entry.get())
                usos = int(usos_entry.get())
                
                if not codigo:
                    messagebox.showwarning("Erro", "Código do cupom é obrigatório!")
                    return
                
                if desconto <= 0 or desconto > 100:
                    messagebox.showwarning("Erro", "Desconto deve ser entre 1% e 100%!")
                    return
                
                criado_por = self.sistema.usuario_atual.nome if self.sistema.usuario_atual.nome else "Funcionário"
                success, message = self.sistema.criar_cupom(codigo, desconto, validade, usos, criado_por)
                messagebox.showinfo("Cupom", message)
                if success:
                    self.create_main_frame()
                    
            except ValueError:
                messagebox.showerror("Erro", "Digite valores numéricos válidos!")
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="Criar Cupom", command=criar_cupom).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Voltar", command=self.create_main_frame).pack(side='left', padx=5)
    
    def show_gerenciar_usuarios(self):
        if not self.verificar_acesso_funcionario(3):
            return
        
        self.clear_frame()
        
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        ttk.Label(main_frame, text="👥 GERENCIAR USUÁRIOS", style='Title.TLabel').pack(pady=20)
        
        # Treeview para usuários
        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill='both', expand=True, pady=10)
        
        columns = ('Nome', 'Email', 'Tipo', 'Departamento', 'Nível Acesso')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        for usuario in self.sistema.usuarios:
            if usuario.tipo == "funcionario":
                departamento = usuario.departamento
                nivel = ["Básico", "Gerente", "Administrador"][usuario.nivel_acesso - 1]
            else:
                departamento = "-"
                nivel = "-"
            
            tree.insert('', 'end', values=(
                usuario.nome if usuario.nome else "Não informado",
                usuario.email,
                "Funcionário" if usuario.tipo == "funcionario" else "Cliente",
                departamento,
                nivel
            ))
        
        tree.pack(side='left', fill='both', expand=True)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="➕ Cadastrar Funcionário", 
                  command=self.show_cadastro_funcionario).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Voltar", command=self.create_main_frame).pack(side='left', padx=5)
    
    def show_cadastro_funcionario(self):
        self.clear_frame()
        
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        ttk.Label(main_frame, text="👥 CADASTRAR FUNCIONÁRIO", style='Title.TLabel').pack(pady=20)
        
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(pady=20)
        
        ttk.Label(form_frame, text="Nome:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        nome_entry = ttk.Entry(form_frame, width=30)
        nome_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="Email:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        email_entry = ttk.Entry(form_frame, width=30)
        email_entry.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="Senha:").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        senha_entry = ttk.Entry(form_frame, width=30, show='*')
        senha_entry.grid(row=2, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="Departamento:").grid(row=3, column=0, padx=5, pady=5, sticky='e')
        departamento_entry = ttk.Entry(form_frame, width=30)
        departamento_entry.grid(row=3, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="Nível de Acesso:").grid(row=4, column=0, padx=5, pady=5, sticky='e')
        nivel_var = tk.StringVar(value="1")
        nivel_combo = ttk.Combobox(form_frame, textvariable=nivel_var, values=["1 - Básico", "2 - Gerente", "3 - Administrador"], width=27)
        nivel_combo.grid(row=4, column=1, padx=5, pady=5)
        
        def cadastrar_funcionario():
            email = email_entry.get()
            senha = senha_entry.get()
            nome = nome_entry.get()
            departamento = departamento_entry.get()
            nivel = int(nivel_var.get().split(" - ")[0])
            
            success, message = self.sistema.cadastrar_usuario(
                email, senha, nome, None, "funcionario", departamento, nivel
            )
            messagebox.showinfo("Cadastro", message)
            if success:
                self.show_gerenciar_usuarios()
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="Cadastrar", command=cadastrar_funcionario).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Voltar", command=self.show_gerenciar_usuarios).pack(side='left', padx=5)
    
    def show_analise_estoque(self):
        if not self.verificar_acesso_funcionario(2):
            return
        
        self.clear_frame()
        
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        ttk.Label(main_frame, text="📈 ANÁLISE DE ESTOQUE", style='Title.TLabel').pack(pady=20)
        
        analise = self.sistema.obter_analise_estoque()
        
        # Estatísticas
        stats_frame = ttk.Frame(main_frame)
        stats_frame.pack(pady=10, fill='x')
        
        ttk.Label(stats_frame, text=f"Valor Total em Estoque: R$ {analise['valor_total_estoque']:.2f}",
                 font=('Arial', 12, 'bold')).pack(pady=5)
        
        ttk.Label(stats_frame, text=f"Total de Produtos Ativos: {analise['total_produtos_ativos']}",
                 font=('Arial', 10)).pack(pady=2)
        
        ttk.Label(stats_frame, text=f"Produtos com Estoque Baixo: {len(analise['produtos_baixo_estoque'])}",
                 font=('Arial', 10), foreground='orange').pack(pady=2)
        
        ttk.Label(stats_frame, text=f"Produtos Sem Estoque: {len(analise['produtos_sem_estoque'])}",
                 font=('Arial', 10), foreground='red').pack(pady=2)
        
        # Produtos com estoque baixo
        if analise['produtos_baixo_estoque']:
            ttk.Label(main_frame, text="PRODUTOS COM ESTOQUE BAIXO:", font=('Arial', 10, 'bold')).pack(pady=10)
            
            baixo_tree = ttk.Treeview(main_frame, columns=('ID', 'Nome', 'Estoque', 'Preço'), show='headings', height=5)
            for col in ('ID', 'Nome', 'Estoque', 'Preço'):
                baixo_tree.heading(col, text=col)
                baixo_tree.column(col, width=100)
            
            for produto in analise['produtos_baixo_estoque']:
                baixo_tree.insert('', 'end', values=(
                    produto.id, produto.nome, produto.estoque, f"R$ {produto.preco:.2f}"
                ))
            
            baixo_tree.pack(pady=5)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="Voltar", command=self.create_main_frame).pack(side='left', padx=5)
    
    def show_todos_pedidos(self):
        if not self.verificar_acesso_funcionario(2):
            return
        
        self.clear_frame()
        
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        ttk.Label(main_frame, text="📦 TODOS OS PEDIDOS", style='Title.TLabel').pack(pady=20)
        
        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill='both', expand=True, pady=10)
        
        columns = ('Número', 'Cliente', 'Total', 'Data', 'Status', 'Itens')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        for pedido in self.sistema.pedidos_todos:
            cliente_nome = pedido.cliente.nome if pedido.cliente.nome else pedido.cliente.email
            itens = ", ".join([item.nome for item in pedido.itens[:2]])  # Mostra apenas 2 itens
            if len(pedido.itens) > 2:
                itens += f" ... (+{len(pedido.itens)-2})"
            
            tree.insert('', 'end', values=(
                pedido.numero,
                cliente_nome,
                f"R$ {pedido.valor_total:.2f}",
                pedido.data.strftime("%d/%m/%Y %H:%M"),
                pedido.status,
                itens
            ))
        
        tree.pack(side='left', fill='both', expand=True)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="Voltar", command=self.create_main_frame).pack(side='left', padx=5)

def main():
    root = tk.Tk()
    app = AtomaxApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()