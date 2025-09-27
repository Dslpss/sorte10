import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from blaze_analyzer import BlazeAnalyzer

class BlazeGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Analisador de Padrões da Blaze")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        self.analyzer = BlazeAnalyzer()
        
        # Criar frames
        self.frame_input = ttk.Frame(root, padding="10")
        self.frame_input.pack(fill=tk.BOTH, expand=False)
        
        self.frame_results = ttk.Frame(root, padding="10")
        self.frame_results.pack(fill=tk.BOTH, expand=True)
        
        self.frame_history = ttk.Frame(self.frame_results, padding="10")
        self.frame_history.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.frame_analysis = ttk.Frame(self.frame_results, padding="10")
        self.frame_analysis.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Criar widgets para entrada de dados
        ttk.Label(self.frame_input, text="Adicionar Resultado:").grid(row=0, column=0, padx=5, pady=5)
        
        self.number_var = tk.StringVar()
        self.number_entry = ttk.Entry(self.frame_input, textvariable=self.number_var, width=5)
        self.number_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(self.frame_input, text="Número (0-14)").grid(row=1, column=1, padx=5, pady=0)
        
        # Botões para adicionar resultados
        ttk.Button(self.frame_input, text="Adicionar", command=self.add_result).grid(row=0, column=2, padx=5, pady=5)
        ttk.Button(self.frame_input, text="Analisar", command=self.analyze_data).grid(row=0, column=3, padx=5, pady=5)
        ttk.Button(self.frame_input, text="Limpar", command=self.clear_data).grid(row=0, column=4, padx=5, pady=5)
        
        # Atalhos para números comuns
        self.create_number_buttons()
        
        # Área para exibir histórico
        ttk.Label(self.frame_history, text="Histórico de Resultados:").pack(anchor=tk.W)
        
        self.history_frame = ttk.Frame(self.frame_history)
        self.history_frame.pack(fill=tk.BOTH, expand=True)
        
        self.history_canvas = tk.Canvas(self.history_frame)
        self.scrollbar = ttk.Scrollbar(self.history_frame, orient="vertical", command=self.history_canvas.yview)
        self.scrollable_frame = ttk.Frame(self.history_canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.history_canvas.configure(
                scrollregion=self.history_canvas.bbox("all")
            )
        )
        
        self.history_canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.history_canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.history_canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        # Área para exibir análise
        ttk.Label(self.frame_analysis, text="Análise de Padrões:").pack(anchor=tk.W)
        
        self.analysis_text = tk.Text(self.frame_analysis, height=10, width=40)
        self.analysis_text.pack(fill=tk.BOTH, expand=True)
        
        # Área para gráfico
        self.figure_frame = ttk.Frame(self.frame_analysis)
        self.figure_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Inicializar histórico
        self.update_history()
    
    def create_number_buttons(self):
        number_frame = ttk.Frame(self.frame_input)
        number_frame.grid(row=2, column=0, columnspan=5, padx=5, pady=5)
        
        # Criar botões para números 0-14
        for i in range(15):
            btn = ttk.Button(
                number_frame, 
                text=str(i),
                width=3,
                command=lambda num=i: self.add_specific_number(num)
            )
            
            # Definir cores para os botões
            if i == 0:
                btn.configure(style="White.TButton")
            elif 1 <= i <= 7:
                btn.configure(style="Red.TButton")
            else:
                btn.configure(style="Black.TButton")
            
            row = i // 5
            col = i % 5
            btn.grid(row=row, column=col, padx=2, pady=2)
        
        # Configurar estilos para os botões
        style = ttk.Style()
        style.configure("Red.TButton", foreground="red")
        style.configure("Black.TButton", foreground="black")
        style.configure("White.TButton", foreground="green")
    
    def add_specific_number(self, number):
        self.number_var.set(str(number))
        self.add_result()
    
    def add_result(self):
        try:
            number = int(self.number_var.get())
            if 0 <= number <= 14:
                self.analyzer.add_manual_result(number)
                self.number_var.set("")
                self.update_history()
            else:
                messagebox.showerror("Erro", "O número deve estar entre 0 e 14.")
        except ValueError:
            messagebox.showerror("Erro", "Por favor, insira um número válido.")
    
    def update_history(self):
        # Limpar histórico atual
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        # Adicionar resultados ao histórico
        for i, result in enumerate(reversed(self.analyzer.manual_data)):
            number = result.get("roll")
            color = result.get("color")
            
            frame = ttk.Frame(self.scrollable_frame)
            frame.pack(fill=tk.X, padx=5, pady=2)
            
            # Determinar cor do texto
            text_color = "black"
            if color == "red":
                text_color = "red"
            elif color == "white":
                text_color = "green"
            
            label = ttk.Label(
                frame, 
                text=f"{i+1}. Número: {number}, Cor: {color}",
                foreground=text_color
            )
            label.pack(side=tk.LEFT)
    
    def analyze_data(self):
        if not self.analyzer.manual_data:
            messagebox.showinfo("Informação", "Sem dados para analisar. Adicione alguns resultados primeiro.")
            return
        
        analysis = self.analyzer.analyze_manual_data()
        
        # Limpar texto de análise
        self.analysis_text.delete(1.0, tk.END)
        
        # Adicionar distribuição de cores
        self.analysis_text.insert(tk.END, "Distribuição de Cores:\n")
        for color, count in analysis["color_distribution"].items():
            self.analysis_text.insert(tk.END, f"{color}: {count}\n")
        
        # Adicionar padrões
        self.analysis_text.insert(tk.END, "\nPadrões mais comuns (sequências de 3 cores):\n")
        for pattern, count in list(analysis["patterns"].items())[:5]:
            self.analysis_text.insert(tk.END, f"{pattern}: {count} ocorrências\n")
        
        # Adicionar sugestão
        self.analysis_text.insert(tk.END, f"\nSugestão para próxima aposta: {analysis['suggestion']}\n")
        
        # Criar gráfico
        self.create_chart(analysis["color_distribution"])
    
    def create_chart(self, color_distribution):
        # Limpar frame do gráfico
        for widget in self.figure_frame.winfo_children():
            widget.destroy()
        
        # Criar figura
        fig, ax = plt.subplots(figsize=(4, 3))
        
        colors = list(color_distribution.keys())
        counts = list(color_distribution.values())
        
        # Definir cores para as barras
        bar_colors = []
        for color in colors:
            if color == "red":
                bar_colors.append("red")
            elif color == "black":
                bar_colors.append("black")
            else:
                bar_colors.append("green")
        
        # Criar gráfico de barras
        ax.bar(colors, counts, color=bar_colors)
        ax.set_title("Distribuição de Cores")
        ax.set_ylabel("Frequência")
        
        # Adicionar figura ao frame
        canvas = FigureCanvasTkAgg(fig, master=self.figure_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def clear_data(self):
        if messagebox.askyesno("Confirmar", "Tem certeza que deseja limpar todos os dados?"):
            self.analyzer.clear_manual_data()
            self.update_history()
            
            # Limpar área de análise
            self.analysis_text.delete(1.0, tk.END)
            
            # Limpar gráfico
            for widget in self.figure_frame.winfo_children():
                widget.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = BlazeGUI(root)
    root.mainloop()