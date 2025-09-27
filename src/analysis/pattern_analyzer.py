#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Módulo para análise de padrões nos resultados do Double da Blaze.
"""

import logging
import numpy as np
from collections import Counter, defaultdict

class PatternAnalyzer:
    """Classe para análise de padrões nos resultados do Double da Blaze."""
    
    def __init__(self, config=None):
        """
        Inicializa o analisador de padrões.
        
        Args:
            config (dict): Configurações para análise de padrões.
        """
        self.logger = logging.getLogger(__name__)
        self.config = config or {}
        self.min_pattern_length = self.config.get('min_pattern_length', 3)
        self.max_pattern_length = self.config.get('max_pattern_length', 10)
        self.logger.info("PatternAnalyzer inicializado")
    
    def analyze_data(self, results):
        """
        Analisa os dados para identificar padrões.
        
        Args:
            results (list): Lista de resultados para análise.
            
        Returns:
            dict: Análise de padrões encontrados.
        """
        if not results:
            self.logger.warning("Sem dados para análise")
            return {}
        
        self.logger.info(f"Analisando {len(results)} resultados")
        
        # Extrai cores e números
        colors = [r.get('color', '') for r in results]
        numbers = [r.get('roll', 0) for r in results]
        
        analysis = {
            'color_distribution': self._calculate_color_distribution(colors),
            'number_distribution': self._calculate_number_distribution(numbers),
            'color_patterns': self._find_patterns(colors),
            'number_patterns': self._find_patterns(numbers),
            'streaks': self._find_streaks(colors)
        }
        
        self.logger.info("Análise de padrões concluída")
        return analysis
    
    def _calculate_color_distribution(self, colors):
        """Calcula a distribuição de cores."""
        counter = Counter(colors)
        total = len(colors)
        
        return {
            'counts': dict(counter),
            'percentages': {color: count/total*100 for color, count in counter.items()}
        }
    
    def _calculate_number_distribution(self, numbers):
        """Calcula a distribuição de números."""
        counter = Counter(numbers)
        return dict(counter)
    
    def _find_patterns(self, sequence):
        """Encontra padrões na sequência."""
        patterns = {}
        
        for length in range(self.min_pattern_length, min(self.max_pattern_length, len(sequence)//2)):
            pattern_counts = defaultdict(int)
            
            for i in range(len(sequence) - length + 1):
                pattern = tuple(sequence[i:i+length])
                pattern_counts[pattern] += 1
            
            # Filtra padrões que ocorrem mais de uma vez
            frequent_patterns = {str(pattern): count for pattern, count in pattern_counts.items() 
                               if count > 1}
            
            if frequent_patterns:
                patterns[length] = frequent_patterns
        
        return patterns
    
    def _find_streaks(self, colors):
        """Encontra sequências de cores repetidas."""
        streaks = {'red': 0, 'black': 0, 'white': 0}
        current_streak = {'color': None, 'count': 0}
        
        for color in colors:
            if color == current_streak['color']:
                current_streak['count'] += 1
            else:
                if current_streak['color'] and current_streak['count'] > streaks.get(current_streak['color'], 0):
                    streaks[current_streak['color']] = current_streak['count']
                current_streak = {'color': color, 'count': 1}
        
        # Verifica a última sequência
        if current_streak['color'] and current_streak['count'] > streaks.get(current_streak['color'], 0):
            streaks[current_streak['color']] = current_streak['count']
            
        return streaks
    
    def analyze_new_data(self, new_result, recent_results):
        """
        Analisa um novo resultado no contexto dos resultados recentes.
        
        Args:
            new_result (dict): Novo resultado a ser analisado.
            recent_results (list): Lista de resultados recentes.
            
        Returns:
            dict: Análise do novo resultado.
        """
        all_results = recent_results + [new_result]
        return self.analyze_data(all_results)