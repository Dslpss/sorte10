#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Modelo de predição para o Double da Blaze.
"""

import logging
from collections import Counter

class PredictionModel:
    """Classe para predição de resultados do Double da Blaze."""
    
    def __init__(self, config=None):
        """
        Inicializa o modelo de predição.
        
        Args:
            config (dict): Configurações do modelo de predição
        """
        self.logger = logging.getLogger(__name__)
        self.config = config or {}
        self.result_history = []
        self.prediction_history = []
        self.accuracy = 0.0
        
    def update_history(self, results):
        """
        Atualiza o histórico de resultados.
        
        Args:
            results (list): Lista de resultados recentes
        """
        self.result_history = results
        self.logger.info(f"Histórico de resultados atualizado com {len(results)} entradas")
        
    def predict_next_color(self):
        """
        Prediz a próxima cor com base nos dados históricos.
        
        Returns:
            dict: Dicionário com as probabilidades de cada cor
        """
        if not self.result_history:
            return {"red": 0.33, "black": 0.33, "white": 0.33}
        
        # Conta a frequência de cada cor
        colors = []
        for result in self.result_history:
            roll = result.get('roll')
            if roll == 0:
                colors.append('white')
            elif 1 <= roll <= 7:
                colors.append('red')
            else:
                colors.append('black')
        
        color_counts = Counter(colors)
        total = len(colors)
        
        # Calcula as probabilidades
        probabilities = {
            "red": color_counts.get("red", 0) / total,
            "black": color_counts.get("black", 0) / total,
            "white": color_counts.get("white", 0) / total
        }
        
        return probabilities
    
    def evaluate_prediction(self, prediction, actual_result):
        """
        Avalia a precisão da predição.
        
        Args:
            prediction (dict): Predição feita
            actual_result (int): Resultado real
            
        Returns:
            float: Precisão da predição (0 a 1)
        """
        # Implementação básica
        return 0.0
    
    def get_performance_metrics(self):
        """
        Retorna métricas de desempenho do modelo.
        
        Returns:
            dict: Métricas de desempenho
        """
        return {
            "accuracy": self.accuracy,
            "predictions_made": len(self.prediction_history),
            "correct_predictions": 0
        }