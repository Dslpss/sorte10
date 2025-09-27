import requests
import json
import time
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

class BlazeAnalyzer:
    def __init__(self):
        self.base_url = "https://blaze.com/api/roulette_games/recent"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        self.data = []
        self.manual_data = []
        
    def fetch_recent_data(self, limit=100):
        """
        Obtém os dados recentes do Double da Blaze
        
        Args:
            limit (int): Número de resultados a serem obtidos
            
        Returns:
            list: Lista com os resultados recentes
        """
        try:
            response = requests.get(f"{self.base_url}?page=1&size={limit}", headers=self.headers)
            if response.status_code == 200:
                self.data = response.json()
                return self.data
            else:
                print(f"Erro ao obter dados: {response.status_code}")
                return []
        except Exception as e:
            print(f"Erro na requisição: {str(e)}")
            return []
    
    def analyze_colors(self):
        """
        Analisa a distribuição de cores nos resultados
        
        Returns:
            dict: Dicionário com a contagem de cada cor
        """
        if not self.data:
            print("Sem dados para analisar. Execute fetch_recent_data() primeiro.")
            return {}
        
        colors = {"red": 0, "black": 0, "white": 0}
        
        for result in self.data:
            roll = result.get("roll")
            if roll == 0:
                colors["white"] += 1
            elif roll >= 1 and roll <= 7:
                colors["red"] += 1
            elif roll >= 8 and roll <= 14:
                colors["black"] += 1
        
        return colors
    
    def find_patterns(self, pattern_length=3):
        """
        Identifica padrões recorrentes nos resultados
        
        Args:
            pattern_length (int): Tamanho do padrão a ser procurado
            
        Returns:
            dict: Dicionário com os padrões encontrados e suas frequências
        """
        if not self.data or len(self.data) < pattern_length:
            print("Dados insuficientes para análise de padrões.")
            return {}
        
        # Converter resultados para cores
        color_sequence = []
        for result in self.data:
            roll = result.get("roll")
            if roll == 0:
                color_sequence.append("W")  # White
            elif roll >= 1 and roll <= 7:
                color_sequence.append("R")  # Red
            elif roll >= 8 and roll <= 14:
                color_sequence.append("B")  # Black
        
        # Inverter a sequência para que os resultados mais recentes fiquem no final
        color_sequence.reverse()
        
        # Encontrar padrões
        patterns = {}
        for i in range(len(color_sequence) - pattern_length + 1):
            pattern = "".join(color_sequence[i:i+pattern_length])
            if pattern in patterns:
                patterns[pattern] += 1
            else:
                patterns[pattern] = 1
        
        # Ordenar padrões por frequência
        sorted_patterns = {k: v for k, v in sorted(patterns.items(), key=lambda item: item[1], reverse=True)}
        
        return sorted_patterns
    
    def add_manual_result(self, number, color=None):
        """
        Adiciona um resultado manualmente
        
        Args:
            number (int): Número do resultado (0-14)
            color (str, optional): Cor do resultado ('red', 'black', 'white'). 
                                  Se não for fornecido, será determinado pelo número.
        
        Returns:
            list: Lista atualizada com os resultados manuais
        """
        if color is None:
            if number == 0:
                color = "white"
            elif 1 <= number <= 7:
                color = "red"
            elif 8 <= number <= 14:
                color = "black"
            else:
                print(f"Número inválido: {number}. Deve estar entre 0 e 14.")
                return self.manual_data
        
        # Criar um objeto de resultado similar ao da API
        timestamp = int(time.time() * 1000)
        result = {
            "id": f"manual_{timestamp}",
            "created_at": datetime.now().isoformat(),
            "color": color,
            "roll": number,
            "server_seed": "manual_entry"
        }
        
        self.manual_data.append(result)
        print(f"Resultado adicionado: Número {number}, Cor {color}")
        return self.manual_data
    
    def analyze_manual_data(self):
        """
        Analisa os dados inseridos manualmente
        
        Returns:
            dict: Dicionário com análises dos dados manuais
        """
        if not self.manual_data:
            print("Sem dados manuais para analisar. Adicione resultados com add_manual_result().")
            return {}
        
        # Substituir dados da API pelos dados manuais para análise
        temp_data = self.data
        self.data = self.manual_data
        
        # Realizar análises
        colors = self.analyze_colors()
        patterns = self.find_patterns(3)
        suggestion = self.suggest_next_bet()
        
        # Restaurar dados originais
        self.data = temp_data
        
        return {
            "color_distribution": colors,
            "patterns": patterns,
            "suggestion": suggestion
        }
    
    def clear_manual_data(self):
        """
        Limpa todos os dados inseridos manualmente
        """
        self.manual_data = []
        print("Dados manuais limpos com sucesso.")
    
    def plot_color_distribution(self):
        """
        Plota um gráfico com a distribuição de cores
        """
        colors_count = self.analyze_colors()
        if not colors_count:
            return
        
        plt.figure(figsize=(10, 6))
        bars = plt.bar(colors_count.keys(), colors_count.values(), color=['red', 'black', 'white'])
        
        # Adicionar valores nas barras
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                    f'{height}', ha='center', va='bottom')
        
        plt.title('Distribuição de Cores no Double da Blaze')
        plt.xlabel('Cores')
        plt.ylabel('Frequência')
        plt.savefig('color_distribution.png')
        plt.show()
    
    def suggest_next_bet(self, last_results=10):
        """
        Sugere a próxima aposta com base nos padrões identificados
        
        Args:
            last_results (int): Número de resultados recentes a considerar
            
        Returns:
            str: Cor sugerida para a próxima aposta
        """
        if not self.data or len(self.data) < last_results:
            print("Dados insuficientes para sugerir aposta.")
            return None
        
        # Obter os últimos resultados
        recent_results = self.data[:last_results]
        recent_results.reverse()  # Mais antigos primeiro
        
        # Contar sequências de cores
        red_streak = 0
        black_streak = 0
        white_count = 0
        
        for result in recent_results:
            roll = result.get("roll")
            if roll == 0:
                white_count += 1
                red_streak = 0
                black_streak = 0
            elif roll >= 1 and roll <= 7:  # Vermelho
                red_streak += 1
                black_streak = 0
            elif roll >= 8 and roll <= 14:  # Preto
                black_streak += 1
                red_streak = 0
        
        # Lógica simples de sugestão baseada em padrões observados
        if red_streak >= 3:
            return "black"  # Após 3 vermelhos seguidos, apostar no preto
        elif black_streak >= 3:
            return "red"    # Após 3 pretos seguidos, apostar no vermelho
        elif white_count == 0 and last_results >= 20:
            return "white"  # Se não saiu branco nos últimos 20, considerar branco
        else:
            # Verificar qual cor apareceu menos recentemente
            last_colors = []
            for result in recent_results[-3:]:  # Últimos 3 resultados
                roll = result.get("roll")
                if roll == 0:
                    last_colors.append("white")
                elif roll >= 1 and roll <= 7:
                    last_colors.append("red")
                elif roll >= 8 and roll <= 14:
                    last_colors.append("black")
            
            if "red" not in last_colors:
                return "red"
            elif "black" not in last_colors:
                return "black"
            else:
                # Retornar a cor mais frequente nos dados históricos
                colors = self.analyze_colors()
                return max(colors, key=colors.get)

def main():
    analyzer = BlazeAnalyzer()
    print("Obtendo dados recentes do Double da Blaze...")
    data = analyzer.fetch_recent_data(limit=100)
    
    if not data:
        print("Não foi possível obter dados. Verifique sua conexão.")
        return
    
    print(f"Foram obtidos {len(data)} resultados recentes.")
    
    # Analisar distribuição de cores
    colors = analyzer.analyze_colors()
    print("\nDistribuição de cores:")
    for color, count in colors.items():
        print(f"{color}: {count} ({count/len(data)*100:.2f}%)")
    
    # Encontrar padrões
    print("\nPadrões mais comuns (sequências de 3 cores):")
    patterns = analyzer.find_patterns(pattern_length=3)
    for i, (pattern, count) in enumerate(list(patterns.items())[:10]):
        print(f"{pattern}: {count} ocorrências")
    
    # Sugerir próxima aposta
    next_bet = analyzer.suggest_next_bet(last_results=10)
    print(f"\nSugestão para próxima aposta: {next_bet}")
    
    # Plotar distribuição de cores
    print("\nGerando gráfico de distribuição de cores...")
    analyzer.plot_color_distribution()

if __name__ == "__main__":
    analyzer = BlazeAnalyzer()
    
    print("\n=== ANALISADOR DE PADRÕES DA BLAZE ===")
    print("1. Usar dados da API Blaze")
    print("2. Inserir dados manualmente")
    choice = input("Escolha uma opção (1/2): ")
    
    if choice == "1":
        # Usar dados da API
        print("\nBuscando dados recentes da Blaze...")
        results = analyzer.fetch_recent_data(20)
        print(f"Obtidos {len(results)} resultados recentes.")
        
        # Analisar distribuição de cores
        colors = analyzer.analyze_colors()
        print("\nDistribuição de cores:")
        for color, count in colors.items():
            print(f"{color}: {count}")
        
        # Encontrar padrões
        patterns = analyzer.find_patterns(3)
        print("\nPadrões mais comuns (sequências de 3 cores):")
        for pattern, count in list(patterns.items())[:5]:
            print(f"{pattern}: {count} ocorrências")
        
        # Sugerir próxima aposta
        suggestion = analyzer.suggest_next_bet()
        print(f"\nSugestão para próxima aposta: {suggestion}")
        
        # Plotar distribuição de cores
        analyzer.plot_color_distribution()
        
    elif choice == "2":
        # Modo de entrada manual
        print("\n=== MODO DE ENTRADA MANUAL ===")
        print("Insira os resultados um por um. Digite 'analisar' para ver os padrões ou 'sair' para encerrar.")
        
        while True:
            entry = input("\nDigite o número (0-14) ou comando (analisar/limpar/sair): ")
            
            if entry.lower() == "sair":
                break
            elif entry.lower() == "analisar":
                if not analyzer.manual_data:
                    print("Sem dados para analisar. Adicione alguns resultados primeiro.")
                    continue
                
                analysis = analyzer.analyze_manual_data()
                
                print("\n=== ANÁLISE DOS DADOS MANUAIS ===")
                print("\nDistribuição de cores:")
                for color, count in analysis["color_distribution"].items():
                    print(f"{color}: {count}")
                
                print("\nPadrões mais comuns (sequências de 3 cores):")
                for pattern, count in list(analysis["patterns"].items())[:5]:
                    print(f"{pattern}: {count} ocorrências")
                
                print(f"\nSugestão para próxima aposta: {analysis['suggestion']}")
                
                # Plotar distribuição de cores
                analyzer.plot_color_distribution()
                
            elif entry.lower() == "limpar":
                analyzer.clear_manual_data()
            else:
                try:
                    number = int(entry)
                    if 0 <= number <= 14:
                        analyzer.add_manual_result(number)
                    else:
                        print("Número inválido. Deve estar entre 0 e 14.")
                except ValueError:
                    print("Entrada inválida. Digite um número entre 0 e 14 ou um comando.")
    
    else:
        print("Opção inválida. Encerrando programa.")
    main()