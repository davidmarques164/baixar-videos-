import hashlib
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, simpledialog, ttk
from urllib.parse import urlparse

BASE = Path(__file__).resolve().parent
PARCIAL = BASE / "parcial"
PRONTO = BASE / "pronto"
FILA_JSON = BASE / "fila.json"      # só o que ainda não terminou
CONFIG = BASE / "config.json"       # pasta escolhida
RCLONE = str(BASE / "rclone.exe") if (BASE / "rclone.exe").exists() else "rclone"
REMOTO = "drive:"
SEM_JANELA = getattr(subprocess, "CREATE_NO_WINDOW", 0)
AMBIENTE = {**os.environ, "PYTHONIOENCODING": "utf-8",
            "PATH": str(BASE) + os.pathsep + os.environ.get("PATH", "")}


def ler_json(caminho, padrao):
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return padrao


def gravar_json(caminho, dados):
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=1),
                       encoding="utf-8")


def rodar(comando):
    return subprocess.run(comando, capture_output=True, encoding="utf-8",
                          errors="replace", env=AMBIENTE,
                          creationflags=SEM_JANELA)


def limpar_nome(nome):
    return re.sub(r'[\\/:*?"<>|\t\r\n]', "-", nome).strip(" .")[:150]


def link_valido(texto):
    if not texto or any(c.isspace() for c in texto):
        return False
    try:
        url = urlparse(texto)
    except ValueError:
        return False
    return url.scheme in ("http", "https") and bool(url.netloc)


def parece_video(texto):
    """A captura automática só aceita o botão 'Copiar aula', vídeo ou YouTube."""
    link, _, nome = texto.partition("\t")
    if not link_valido(link):
        return False
    url = urlparse(link)
    host = url.hostname or ""
    return bool(nome) or url.path.lower().endswith(
        (".mp4", ".webm", ".m3u8")) or host == "youtu.be" or (
        host.endswith("youtube.com") and url.path != "/")


class SeletorPasta(tk.Toplevel):
    """Navega, cria e escolhe pastas do Drive."""

    def __init__(self, dono, atual):
        super().__init__(dono)
        self.title("Pasta no Drive")
        self.geometry("520x420")
        self.caminho = ""  # sempre começa na raiz
        self.pastas = []
        self.escolhida = None
        self.rotulo = ttk.Label(self)
        self.rotulo.pack(fill="x", padx=8, pady=6)
        self.lista = tk.Listbox(self)
        self.lista.pack(fill="both", expand=True, padx=8)
        self.lista.bind("<Double-Button-1>", lambda e: self.abrir())
        self.lista.bind("<Return>", lambda e: self.abrir())
        barra = ttk.Frame(self)
        barra.pack(fill="x", padx=8, pady=8)
        for texto, acao in (("Voltar", self.voltar), ("Abrir", self.abrir),
                            ("Nova pasta", self.criar),
                            ("Usar esta pasta", self.usar)):
            ttk.Button(barra, text=texto, command=acao).pack(side="left", padx=2)
        self.transient(dono)
        self.atualizar()
        self.wait_visibility()
        self.grab_set()

    def atualizar(self):
        self.rotulo["text"] = "Meu Drive / " + self.caminho + "  (carregando...)"
        self.lista.delete(0, "end")
        self.pastas = []
        self.update_idletasks()
        r = rodar([RCLONE, "lsf", REMOTO + self.caminho])
        self.rotulo["text"] = "Meu Drive / " + self.caminho
        if r.returncode != 0:
            messagebox.showerror("Drive", r.stderr[-600:], parent=self)
            return
        linhas = sorted(r.stdout.splitlines(), key=str.lower)
        self.pastas = [n[:-1] for n in linhas if n.endswith("/")]
        for nome in self.pastas:
            self.lista.insert("end", "📁 " + nome)
        if not self.pastas:
            self.lista.insert("end", "(nenhuma subpasta aqui)")
            self.lista.itemconfig("end", foreground="gray")
        for nome in linhas:
            if not nome.endswith("/"):
                self.lista.insert("end", "     " + nome)
                self.lista.itemconfig("end", foreground="gray")

    def abrir(self):
        escolha = self.lista.curselection()
        if escolha and escolha[0] < len(self.pastas):
            nome = self.pastas[escolha[0]]
            self.caminho = f"{self.caminho}/{nome}".strip("/")
            self.atualizar()

    def voltar(self):
        self.caminho = self.caminho.rpartition("/")[0]
        self.atualizar()

    def criar(self):
        nome = simpledialog.askstring("Nova pasta", "Nome da pasta:", parent=self)
        nome = limpar_nome(nome or "")
        if not nome:
            return
        novo = f"{self.caminho}/{nome}".strip("/")
        r = rodar([RCLONE, "mkdir", REMOTO + novo])
        if r.returncode != 0:
            messagebox.showerror("Drive", r.stderr[-600:], parent=self)
            return
        self.caminho = novo
        self.atualizar()

    def usar(self):
        self.escolhida = self.caminho
        self.destroy()


class App:
    def __init__(self, root):
        self.root = root
        root.title("Baixar curso")
        root.geometry("720x480")
        root.protocol("WM_DELETE_WINDOW", self.fechar)
        self.pasta = ler_json(CONFIG, {}).get("pasta", "Cursos/MeuCurso")
        self.itens = []
        self.tarefas = queue.Queue()  # itens para o trabalhador
        self.avisos = queue.Queue()   # recados das threads para a janela
        self.processo = None

        topo = ttk.Frame(root)
        topo.pack(fill="x", padx=8, pady=8)
        self.rotulo_pasta = ttk.Label(topo, text="Salvar em: Meu Drive / " + self.pasta)
        self.rotulo_pasta.pack(side="left")
        ttk.Button(topo, text="Escolher ou criar pasta",
                   command=self.escolher).pack(side="right")

        entrada = ttk.Frame(root)
        entrada.pack(fill="x", padx=8)
        self.campo = ttk.Entry(entrada)
        self.campo.pack(side="left", fill="x", expand=True)
        ttk.Button(entrada, text="Adicionar link",
                   command=self.adicionar_campo).pack(side="left", padx=4)
        self.monitorar = tk.BooleanVar(value=True)
        ttk.Checkbutton(root, text="Capturar links copiados",
                        variable=self.monitorar).pack(anchor="w", padx=8, pady=4)

        self.tabela = ttk.Treeview(root, columns=("nome", "pasta", "situacao"),
                                   show="headings")
        for col, titulo, largura in (("nome", "Nome", 320), ("pasta", "Pasta", 220),
                                     ("situacao", "Situação", 140)):
            self.tabela.heading(col, text=titulo)
            self.tabela.column(col, width=largura)
        self.tabela.pack(fill="both", expand=True, padx=8)

        rodape = ttk.Frame(root)
        rodape.pack(fill="x", padx=8, pady=8)
        ttk.Button(rodape, text="Tentar de novo", command=self.repetir).pack(side="left")
        ttk.Button(rodape, text="Remover", command=self.remover).pack(side="left", padx=4)
        self.status = ttk.Label(rodape, text="Pronto")
        self.status.pack(side="left", padx=8)

        PARCIAL.mkdir(exist_ok=True)
        PRONTO.mkdir(exist_ok=True)
        for item in ler_json(FILA_JSON, []):
            self.incluir(item)
        # vídeos que a versão anterior deixou soltos em "pronto"
        if any(p.is_file() for p in PRONTO.iterdir()):
            self.tarefas.put({"sobras": True, "pasta": self.pasta})

        self.anterior = self.area()
        threading.Thread(target=self.trabalhador, daemon=True).start()
        self.vigiar()
        self.receber()

    # ---------- janela ----------
    def area(self):
        try:
            return self.root.clipboard_get().strip()
        except tk.TclError:
            return ""

    def vigiar(self):
        self.root.after(800, self.vigiar)
        if not self.monitorar.get():
            return
        atual = self.area()
        if atual and atual != self.anterior:
            self.anterior = atual
            if parece_video(atual):
                self.novo(atual)

    def adicionar_campo(self):
        texto = self.campo.get().strip()
        self.campo.delete(0, "end")
        self.novo(texto)

    def novo(self, texto):
        link, _, nome = texto.partition("\t")
        if not link_valido(link) or any(i["link"] == link for i in self.itens):
            return
        url = urlparse(link)
        if (url.hostname or "").endswith("coursera.org"):
            self.status["text"] = ("Esse é o link da página. "
                                   "Abra a aula e clique em 'Copiar aula'.")
            return
        # sem confirmação: usa o nome da aula ou, se não vier, o título do vídeo
        self.criar_item(link, limpar_nome(nome), self.pasta)

    def criar_item(self, link, nome, pasta):
        chave = hashlib.md5(f"{pasta}|{link}".encode()).hexdigest()[:10]
        self.incluir({"id": chave, "link": link, "nome": nome, "pasta": pasta})
        self.salvar()

    def incluir(self, item):
        if self.tabela.exists(item["id"]):
            return
        self.itens.append(item)
        self.tabela.insert("", "end", iid=item["id"], values=(
            item["nome"] or "(título original)", item["pasta"], "Na fila"))
        self.tarefas.put(item)

    def salvar(self):
        gravar_json(FILA_JSON, [i for i in self.itens if not i.get("feito")])

    def escolher(self):
        seletor = SeletorPasta(self.root, self.pasta)
        self.root.wait_window(seletor)
        if seletor.escolhida is not None:
            self.pasta = seletor.escolhida
            self.rotulo_pasta["text"] = "Salvar em: Meu Drive / " + self.pasta
            gravar_json(CONFIG, {"pasta": self.pasta})

    def selecionados(self):
        ids = self.tabela.selection()
        return [i for i in self.itens if i["id"] in ids]

    def repetir(self):
        for item in self.selecionados():
            if self.tabela.set(item["id"], "situacao") == "Falhou":
                self.tabela.set(item["id"], "situacao", "Na fila")
                self.tarefas.put(item)

    def remover(self):
        for item in self.selecionados():
            if self.tabela.set(item["id"], "situacao") == "Baixando":
                continue
            item["feito"] = item["removido"] = True
            self.tabela.delete(item["id"])
        self.salvar()
        self.itens = [i for i in self.itens if not i.get("removido")]

    def receber(self):
        self.root.after(200, self.receber)
        while not self.avisos.empty():
            tipo, *dados = self.avisos.get()
            if tipo == "status":
                self.status["text"] = dados[0][:90]
            else:
                item, situacao, erro = dados
                if self.tabela.exists(item["id"]):
                    self.tabela.set(item["id"], "situacao", situacao)
                if situacao == "Enviado":
                    item["feito"] = True
                    self.salvar()
                if erro:
                    messagebox.showerror("Falhou", erro, parent=self.root)

    def fechar(self):
        if self.processo and self.processo.poll() is None:
            if not messagebox.askyesno("Sair", "Há um download em andamento. Sair?"):
                return
            self.processo.kill()
        self.root.destroy()

    # ---------- downloads (outra thread) ----------
    def executar(self, comando):
        self.processo = subprocess.Popen(
            comando, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            encoding="utf-8", errors="replace", env=AMBIENTE,
            creationflags=SEM_JANELA)
        ultimas = []
        for linha in self.processo.stdout:
            linha = linha.strip()
            if linha:
                ultimas = (ultimas + [linha])[-6:]
                self.avisos.put(("status", linha))
        if self.processo.wait() != 0:
            raise RuntimeError("\n".join(ultimas))

    def enviar(self, origem, pasta):
        destino = REMOTO + pasta
        r = rodar([RCLONE, "lsf", destino, "--files-only"])
        existentes = {n.lower() for n in r.stdout.splitlines()}
        for arquivo in [p for p in origem.iterdir() if p.is_file()]:
            novo, numero = arquivo.name, 2
            while novo.lower() in existentes:  # não sobrescreve no Drive
                novo = f"{arquivo.stem} ({numero}){arquivo.suffix}"
                numero += 1
            self.executar([RCLONE, "moveto", str(arquivo),
                           f"{destino.rstrip('/')}/{novo}" if pasta else destino + novo])
            existentes.add(novo.lower())

    def trabalhador(self):
        while True:
            item = self.tarefas.get()
            try:
                if item.get("sobras"):
                    self.enviar(PRONTO, item["pasta"])
                    continue
                if item.get("removido"):
                    continue
                self.avisos.put(("fim", item, "Baixando", ""))
                local = PRONTO / item["id"]
                temporario = PARCIAL / item["id"]
                nome = item["nome"].replace("%", "%%")
                modelo = (nome + "%(playlist_index& - {}|)s.%(ext)s" if nome
                          else "%(title).150B.%(ext)s")
                self.executar([
                    sys.executable, "-m", "yt_dlp", "--newline",
                    "--encoding", "utf-8",
                    "--cookies-from-browser", "firefox",
                    "-P", f"home:{local}", "-P", f"temp:{temporario}",
                    "-o", modelo, item["link"]])
                self.enviar(local, item["pasta"])
                shutil.rmtree(local, ignore_errors=True)
                shutil.rmtree(temporario, ignore_errors=True)
                self.avisos.put(("fim", item, "Enviado", ""))
                self.avisos.put(("status", "Pronto"))
            except Exception as erro:
                if item.get("sobras"):
                    self.avisos.put(("status", "Falha ao enviar sobras"))
                else:
                    self.avisos.put(("fim", item, "Falhou", str(erro)[-900:]))


if __name__ == "__main__":
    janela = tk.Tk()
    App(janela)
    janela.mainloop()
