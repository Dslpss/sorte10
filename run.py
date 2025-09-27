#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Programa principal para análise do Double da Blaze.
"""

import os
import sys
import logging
from src.config.settings import load_config
from src.api.blaze_api import BlazeAPI
from src.data.data_collector import DataCollector
from src.analysis.pattern_analyzer import PatternAnalyzer
from src.models.prediction_model import PredictionModel
from src.database.db_manager import DatabaseManager
from src.notifications.alert_system import AlertSystem
from src.ui.simple_gui import SimpleGUI
from src.utils.helpers import setup_logging

def main():
    """Função principal do programa."""
    # Configura os diretórios
    base_dir = os.path.dirname(os.path.abspath(__file__))
    log_dir = os.path.join(base_dir, 'logs')
    config_dir = os.path.join(base_dir, 'src', 'config')
    data_dir = os.path.join(base_dir, 'data')
    
    # Configura o logging
    logger = setup_logging(log_dir)
    logger.info("Iniciando o Blaze Double Analyzer")
    
    try:
        # Carrega as configurações
        config_file = os.path.join(config_dir, 'config.json')
        config = load_config(config_file)
        logger.info("Configurações carregadas com sucesso")
        
        # Inicializa os componentes
        api_client = BlazeAPI(config.get('api', {}))
        logger.info("Cliente API inicializado")
        
        db_path = os.path.join(data_dir, 'blaze_data.db')
        db_manager = DatabaseManager(db_path)
        logger.info("Gerenciador de banco de dados inicializado")
        
        data_collector = DataCollector(api_client, db_manager, config.get('data_collection', {}))
        logger.info("Coletor de dados inicializado")
        
        pattern_analyzer = PatternAnalyzer(config.get('analysis', {}))
        logger.info("Analisador de padrões inicializado")
        
        prediction_model = PredictionModel(config.get('prediction_model', {}))
        logger.info("Modelo de predição inicializado")
        
        alert_system = AlertSystem(config.get('notifications', {}))
        logger.info("Sistema de alertas inicializado")
        
        # Inicia a interface gráfica
        gui = SimpleGUI(config.get('ui', {}), api_client, data_collector, pattern_analyzer, db_manager, alert_system)
        logger.info("Interface gráfica inicializada")
        
        # Inicia a aplicação
        gui.start()
        
    except Exception as e:
        logger.error(f"Erro ao iniciar o programa: {str(e)}", exc_info=True)
        print(f"Erro: {str(e)}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())