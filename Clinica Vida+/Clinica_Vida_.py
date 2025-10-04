import tkinter as tk
from tkinter import ttk, messagebox

class ClinicaVidaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🩺 Clínica Vida+")
        self.geometry("950x650")
        self.configure(bg="#1e1e2f")
        self.resizable(False, False)

        # Variável global da fila
        self.fila = []

        # Notebook com abas
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Criar abas
        self.cadastro_tab = CadastroTab(self.notebook, self)
        self.controle_tab = ControleAcessoTab(self.notebook, self)
        self.fila_tab = FilaTab(self.notebook, self)

        self.notebook.add(self.cadastro_tab, text="Cadastro de Pacientes")
        self.notebook.add(self.controle_tab, text="Controle de Acesso")
        self.notebook.add(self.fila_tab, text="Fila de Atendimento")

        # Estilo moderno
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook.Tab", font=("Segoe UI", 11, "bold"), padding=[20, 10], background="#3a3a4f", foreground="white")
        style.map("TNotebook.Tab", background=[("selected", "#4db6ac")], foreground=[("selected", "white")])
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=28, background="#2e2e42", foreground="white", fieldbackground="#2e2e42")
        style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"), background="#004d40", foreground="white")

# ------------------------------
# Aba 1: Cadastro de pacientes
# ------------------------------
class CadastroTab(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg="#1e1e2f")
        self.app = app

        tk.Label(self, text="Cadastro de Pacientes", font=("Segoe UI", 16, "bold"), fg="#80cbc4", bg="#1e1e2f").pack(pady=10)

        form_frame = tk.Frame(self, bg="#1e1e2f")
        form_frame.pack(pady=10, padx=20, anchor="w")

        self.entries = {}
        for campo in ["Nome", "CPF", "Idade", "Telefone"]:
            tk.Label(form_frame, text=campo, fg="white", bg="#1e1e2f").pack(anchor="w", pady=2)
            entry = ttk.Entry(form_frame, width=40)
            entry.pack(anchor="w", pady=2)
            self.entries[campo.lower()] = entry

        ttk.Button(self, text="Salvar Paciente", command=self.salvar_paciente).pack(pady=10)

    def salvar_paciente(self):
        nome = self.entries["nome"].get().strip()
        cpf = self.entries["cpf"].get().strip()
        idade = self.entries["idade"].get().strip()
        telefone = self.entries["telefone"].get().strip()

        if not nome or not cpf or not idade or not telefone:
            messagebox.showwarning("Aviso", "Todos os campos são obrigatórios!")
            return

        try:
            idade = int(idade)
            if idade <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Erro", "Idade deve ser um número inteiro positivo!")
            return

        # Armazenar paciente temporariamente em controle de acesso
        self.app.controle_tab.add_paciente_temp({
            "nome": nome,
            "cpf": cpf,
            "idade": idade,
            "telefone": telefone
        })
        messagebox.showinfo("Sucesso", f"Paciente {nome} cadastrado com sucesso!")

        for entry in self.entries.values():
            entry.delete(0, tk.END)

# ------------------------------
# Aba 2: Controle de Acesso
# ------------------------------
class ControleAcessoTab(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg="#1e1e2f")
        self.app = app
        self.pacientes_temp = []  # Pacientes cadastrados aguardando controle

        tk.Label(self, text="Controle de Acesso", font=("Segoe UI", 16, "bold"), fg="#80cbc4", bg="#1e1e2f").pack(pady=10)

        self.check_vars = {}
        cond_frame = tk.Frame(self, bg="#1e1e2f")
        cond_frame.pack(pady=5, padx=20, anchor="w")

        for var, text in zip(["A","B","C","D"], ["Tem agendamento", "Documentos OK", "Médico disponível", "Pagamentos em dia"]):
            v = tk.BooleanVar()
            tk.Checkbutton(cond_frame, text=f"{var}: {text}", variable=v, fg="white", bg="#1e1e2f", selectcolor="#004d40").pack(anchor="w")
            self.check_vars[var] = v

        ttk.Button(self, text="Adicionar à Fila", command=self.adicionar_fila).pack(pady=10)

        # Lista de pacientes temporários
        self.lista_frame = tk.Frame(self, bg="#1e1e2f")
        self.lista_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.tree = ttk.Treeview(self.lista_frame, columns=("Nome", "CPF", "Tipo"), show="headings", height=8)
        for col in ("Nome","CPF","Tipo"):
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center", width=200)
        self.tree.pack(fill="both", expand=True)

        self.tree.tag_configure("normal", background="#1b5e20")
        self.tree.tag_configure("emergencia", background="#b71c1c")

    def add_paciente_temp(self, paciente):
        self.pacientes_temp.append(paciente)

    def pode_ser_atendido(self, A,B,C,D):
        consulta_normal = (A and B and C) or (B and C and D)
        emergencia = C and (B or D)
        return consulta_normal, emergencia

    def adicionar_fila(self):
        if not self.pacientes_temp:
            messagebox.showwarning("Aviso", "Nenhum paciente cadastrado para adicionar.")
            return

        paciente = self.pacientes_temp.pop(0)

        A = self.check_vars["A"].get()
        B = self.check_vars["B"].get()
        C = self.check_vars["C"].get()
        D = self.check_vars["D"].get()

        consulta_normal, emergencia = self.pode_ser_atendido(A,B,C,D)
        if not (consulta_normal or emergencia):
            messagebox.showwarning("Não autorizado", "Paciente não pode ser atendido.")
            return

        tipo = "Consulta Normal" if consulta_normal else "Emergência"
        paciente["tipo"] = tipo
        self.app.fila.append(paciente)
        self.app.fila_tab.atualizar_tabela()

        tag = "normal" if tipo=="Consulta Normal" else "emergencia"
        self.tree.insert("", "end", values=(paciente["nome"], paciente["cpf"], tipo), tags=(tag,))
        messagebox.showinfo("Sucesso", f"{paciente['nome']} adicionado à fila como {tipo}.")

# ------------------------------
# Aba 3: Fila de Atendimento
# ------------------------------
class FilaTab(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg="#1e1e2f")
        self.app = app

        tk.Label(self, text="Fila de Atendimento", font=("Segoe UI", 16, "bold"), fg="#80cbc4", bg="#1e1e2f").pack(pady=10)

        ttk.Button(self, text="Atender próximo paciente", command=self.atender_proximo).pack(pady=5)

        self.tree = ttk.Treeview(self, columns=("Posição","Nome","CPF","Idade","Telefone","Tipo"), show="headings", height=12)
        for col in ("Posição","Nome","CPF","Idade","Telefone","Tipo"):
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center", width=140)
        self.tree.pack(fill="both", expand=True, padx=20, pady=10)

        self.tree.tag_configure("normal", background="#1b5e20")
        self.tree.tag_configure("emergencia", background="#b71c1c")
        self.tree.tag_configure("proximo", background="#1976d2")

    def atualizar_tabela(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for idx,p in enumerate(self.app.fila,1):
            tipo = p["tipo"]
            tag = "proximo" if idx==1 else "normal" if tipo=="Consulta Normal" else "emergencia"
            self.tree.insert("", "end", values=(idx,p["nome"],p["cpf"],p["idade"],p["telefone"],tipo), tags=(tag,))

    def atender_proximo(self):
        if not self.app.fila:
            messagebox.showinfo("Fila vazia","Não há pacientes na fila.")
            return
        paciente = self.app.fila.pop(0)
        messagebox.showinfo("Atendimento", f"Paciente atendido:\n{paciente['nome']} - {paciente['cpf']} ({paciente['tipo']})")
        self.atualizar_tabela()

# ------------------------------
# Rodar sistema
# ------------------------------
if __name__ == "__main__":
    app = ClinicaVidaApp()
    app.mainloop()
