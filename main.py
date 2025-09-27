#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Programa principal para análise avançada de padrões do Double da Blaze.
"""

import os
import sys
import logging
from datetime import datetime

# Adiciona o diretório src ao path para importação dos módulos
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from config.settings import load_config
from api.blaze_api import BlazeAPI
from data.data_collector import DataCollector
from analysis.pattern_analyzer import PatternAnalyzer
from models.prediction_model import PredictionModel
from ui.dashboard import Dashboard
from notifications.alert_system import AlertSystem
from database.storage import DatabaseManager

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join('logs', f'blaze_analyzer_{datetime.now().strftime("%Y%m%d")}.log')),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def main():
    """Função principal do programa."""
    try:
        logger.info("Iniciando o programa de análise do Double da Blaze")
        
        # Carrega as configurações
        config = load_config()
        logger.info("Configurações carregadas com sucesso")
        
        # Inicializa o gerenciador de banco de dados
        db_manager = DatabaseManager(config['database'])
        logger.info("Conexão com banco de dados estabelecida")
        
        # Inicializa a API da Blaze
        blaze_api = BlazeAPI(config['api'])
        
        # Inicializa o coletor de dados
        data_collector = DataCollector(blaze_api, db_manager)
        
        # Coleta dados recentes e históricos
        recent_data = data_collector.collect_recent_data(limit=config['data']['recent_limit'])
        logger.info(f"Coletados {len(recent_data)} resultados recentes")
        
        # Atualiza o banco de dados com os novos dados
        data_collector.update_database()
        
        # Carrega dados históricos do banco de dados
        historical_data = data_collector.load_historical_data(
            days=config['data']['historical_days']
        )
        logger.info(f"Carregados {len(historical_data)} resultados históricos")
        
        # Inicializa o analisador de padrões
        pattern_analyzer = PatternAnalyzer(config['analysis'])
        
        # Analisa os dados
        pattern_results = pattern_analyzer.analyze(recent_data, historical_data)
        logger.info("Análise de padrões concluída")
        
        # Inicializa o modelo de predição
        prediction_model = PredictionModel(config['model'])
        
        # Treina o modelo se necessário
        if config['model']['train_on_startup']:
            prediction_model.train(historical_data)
            logger.info("Modelo de predição treinado")
        
        # Faz predições
        predictions = prediction_model.predict(recent_data[-config['model']['input_sequence_length']:])
        logger.info(f"Predições geradas: {predictions}")
        
        # Inicializa o sistema de alertas
        alert_system = AlertSystem(config['notifications'])
        
        # Configura alertas baseados nas predições
        for prediction in predictions:
            if prediction['confidence'] >= config['notifications']['min_confidence']:
                alert_system.set_alert(prediction)
        
        # Inicializa a interface gráfica se habilitada
        if config['ui']['enabled']:
            dashboard = Dashboard(
                recent_data, 
                historical_data, 
                pattern_results, 
                predictions,
                config['ui']
            )
            dashboard.start()
            logger.info("Interface gráfica iniciada")
        
        # Inicia o monitoramento contínuo se habilitado
        if config['monitoring']['enabled']:
            logger.info("Iniciando monitoramento contínuo")
            data_collector.start_monitoring(
                interval=config['monitoring']['interval'],
                callback=lambda data: process_new_data(
                    data, 
                    pattern_analyzer, 
                    prediction_model, 
                    alert_system, 
                    dashboard if config['ui']['enabled'] else None
                )
            )
        
        logger.info("Programa iniciado com sucesso")
        
    except Exception as e:
        logger.error(f"Erro ao iniciar o programa: {str(e)}", exc_info=True)
        sys.exit(1)

def process_new_data(new_data, pattern_analyzer, prediction_model, alert_system, dashboard=None):
    """Processa novos dados recebidos durante o monitoramento."""
    try:
        # Analisa os novos dados
        pattern_results = pattern_analyzer.analyze_new_data(new_data)
        
        # Faz novas predições
        predictions = prediction_model.predict(new_data)
        
        # Configura alertas baseados nas novas predições
        for prediction in predictions:
            if prediction['confidence'] >= alert_system.min_confidence:
                alert_system.set_alert(prediction)
        
        # Atualiza a interface gráfica se disponível
        if dashboard:
            dashboard.update(new_data, pattern_results, predictions)
            
        logger.info(f"Novos dados processados: {len(new_data)} resultados")
        
    except Exception as e:
        logger.error(f"Erro ao processar novos dados: {str(e)}", exc_info=True)

if __name__ == "__main__":
    main()