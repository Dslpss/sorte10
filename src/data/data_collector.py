#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Módulo para coleta e gerenciamento de dados do Double da Blaze.
"""

import os
import json
import logging
import time
import threading
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class DataCollector:
    """Classe para coleta e gerenciamento de dados do Double da Blaze."""
    
    def __init__(self, api, db_manager):
        """
        Inicializa a classe DataCollector.
        
        Args:
            api: Instância da classe BlazeAPI
            db_manager: Instância do gerenciador de banco de dados
        """
        self.api = api
        self.db_manager = db_manager
        self.recent_data = []
        self.historical_data = []
        self.monitoring_thread = None
        self.stop_monitoring = False
        
    def collect_recent_data(self, limit=100):
        """
        Coleta dados recentes do Double da Blaze.
        
        Args:
            limit (int): Número de resultados a serem obtidos
            
        Returns:
            list: Lista com os resultados recentes formatados
        """
        try:
            raw_data = self.api.get_recent_results(limit)
            
            if not raw_data:
                logger.warning("Nenhum dado recente obtido")
                return []
            
            # Processa os dados
            self.recent_data = [self.api.parse_result(result) for result in raw_data]
            
            # Salva os dados brutos se configurado
            self._save_raw_data(raw_data)
            
            logger.info(f"Coletados {len(self.recent_data)} resultados recentes")
            return self.recent_data
        
        except Exception as e:
            logger.error(f"Erro ao coletar dados recentes: {str(e)}")
            return []
    
    def update_database(self):
        """
        Atualiza o banco de dados com os dados recentes.
        
        Returns:
            bool: True se a atualização foi bem-sucedida, False caso contrário
        """
        if not self.recent_data:
            logger.warning("Sem dados recentes para atualizar o banco de dados")
            return False
        
        try:
            # Filtra apenas os dados que ainda não estão no banco
            existing_ids = self.db_manager.get_existing_ids([d['id'] for d in self.recent_data])
            new_data = [d for d in self.recent_data if d['id'] not in existing_ids]
            
            if not new_data:
                logger.info("Nenhum dado novo para adicionar ao banco de dados")
                return True
            
            # Insere os novos dados
            self.db_manager.insert_results(new_data)
            
            logger.info(f"Banco de dados atualizado com {len(new_data)} novos resultados")
            return True
        
        except Exception as e:
            logger.error(f"Erro ao atualizar banco de dados: {str(e)}")
            return False
    
    def load_historical_data(self, days=30):
        """
        Carrega dados históricos do banco de dados.
        
        Args:
            days (int): Número de dias de histórico a serem carregados
            
        Returns:
            list: Lista com os dados históricos
        """
        try:
            start_date = datetime.now() - timedelta(days=days)
            start_timestamp = int(start_date.timestamp())
            
            self.historical_data = self.db_manager.get_results_since(start_timestamp)
            
            logger.info(f"Carregados {len(self.historical_data)} resultados históricos dos últimos {days} dias")
            return self.historical_data
        
        except Exception as e:
            logger.error(f"Erro ao carregar dados históricos: {str(e)}")
            return []
    
    def start_monitoring(self, interval=5, callback=None):
        """
        Inicia o monitoramento contínuo de novos resultados.
        
        Args:
            interval (int): Intervalo em segundos entre as verificações
            callback (function): Função a ser chamada quando novos dados forem obtidos
        """
        if self.monitoring_thread and self.monitoring_thread.is_alive():
            logger.warning("Monitoramento já está em execução")
            return
        
        self.stop_monitoring = False
        self.monitoring_thread = threading.Thread(
            target=self._monitoring_loop,
            args=(interval, callback),
            daemon=True
        )
        self.monitoring_thread.start()
        logger.info(f"Monitoramento iniciado com intervalo de {interval} segundos")
    
    def stop_monitoring_loop(self):
        """Para o monitoramento contínuo."""
        self.stop_monitoring = True
        if self.monitoring_thread and self.monitoring_thread.is_alive():
            self.monitoring_thread.join(timeout=10)
            logger.info("Monitoramento interrompido")
    
    def _monitoring_loop(self, interval, callback):
        """
        Loop de monitoramento contínuo.
        
        Args:
            interval (int): Intervalo em segundos entre as verificações
            callback (function): Função a ser chamada quando novos dados forem obtidos
        """
        last_id = None
        if self.recent_data:
            last_id = self.recent_data[0]['id']
        
        while not self.stop_monitoring:
            try:
                # Obtém os dados mais recentes
                new_data = self.api.get_recent_results(limit=20)
                
                if not new_data:
                    time.sleep(interval)
                    continue
                
                # Processa os novos dados
                processed_data = [self.api.parse_result(result) for result in new_data]
                
                # Verifica se há novos resultados
                if last_id and processed_data[0]['id'] != last_id:
                    # Encontra o índice do último resultado conhecido
                    new_results = []
                    for i, result in enumerate(processed_data):
                        if result['id'] == last_id:
                            break
                        new_results.append(result)
                    
                    if new_results:
                        # Atualiza o último ID conhecido
                        last_id = new_results[0]['id']
                        
                        # Adiciona os novos resultados ao início da lista de dados recentes
                        self.recent_data = new_results + self.recent_data
                        
                        # Salva os novos dados no banco de dados
                        self.db_manager.insert_results(new_results)
                        
                        logger.info(f"Detectados {len(new_results)} novos resultados")
                        
                        # Chama o callback se fornecido
                        if callback:
                            callback(new_results)
                elif not last_id:
                    # Primeira execução
                    last_id = processed_data[0]['id']
            
            except Exception as e:
                logger.error(f"Erro no loop de monitoramento: {str(e)}")
            
            time.sleep(interval)
    
    def _save_raw_data(self, data):
        """
        Salva os dados brutos em um arquivo.
        
        Args:
            data: Dados a serem salvos
        """
        try:
            # Cria o diretório se não existir
            os.makedirs('data/raw', exist_ok=True)
            
            # Nome do arquivo com timestamp
            filename = f"data/raw/blaze_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)
            
            logger.debug(f"Dados brutos salvos em {filename}")
        
        except Exception as e:
            logger.error(f"Erro ao salvar dados brutos: {str(e)}")