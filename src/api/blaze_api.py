#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Módulo para interação com a API da Blaze.
"""

import requests
import logging
import time
import json
from datetime import datetime

logger = logging.getLogger(__name__)

class BlazeAPI:
    """Classe para interação com a API da Blaze."""
    
    def __init__(self, config):
        """
        Inicializa a classe BlazeAPI.
        
        Args:
            config (dict): Configurações da API
        """
        self.base_url = config.get('base_url', 'https://blaze.com/api/roulette_games/recent')
        self.timeout = config.get('timeout', 10)
        self.max_retries = config.get('max_retries', 3)
        self.retry_delay = config.get('retry_delay', 2)
        self.headers = {
            'User-Agent': config.get('user_agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
        }
        self.session = requests.Session()
        
    def get_recent_results(self, limit=100):
        """
        Obtém os resultados recentes do Double da Blaze.
        
        Args:
            limit (int): Número de resultados a serem obtidos
            
        Returns:
            list: Lista com os resultados recentes
        """
        url = f"{self.base_url}?page=1&size={limit}"
        return self._make_request(url)
    
    def get_result_by_id(self, result_id):
        """
        Obtém um resultado específico pelo ID.
        
        Args:
            result_id (str): ID do resultado
            
        Returns:
            dict: Dados do resultado
        """
        url = f"{self.base_url.replace('recent', '')}/{result_id}"
        return self._make_request(url)
    
    def _make_request(self, url):
        """
        Faz uma requisição à API com retry em caso de falha.
        
        Args:
            url (str): URL da requisição
            
        Returns:
            dict/list: Dados da resposta
        """
        for attempt in range(self.max_retries):
            try:
                response = self.session.get(url, headers=self.headers, timeout=self.timeout)
                response.raise_for_status()
                return response.json()
            except requests.exceptions.RequestException as e:
                logger.warning(f"Tentativa {attempt+1}/{self.max_retries} falhou: {str(e)}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                else:
                    logger.error(f"Falha ao fazer requisição após {self.max_retries} tentativas: {str(e)}")
                    return []
    
    def parse_result(self, result):
        """
        Analisa um resultado e extrai informações relevantes.
        
        Args:
            result (dict): Resultado da API
            
        Returns:
            dict: Dados formatados do resultado
        """
        try:
            roll = result.get('roll')
            color = self._get_color(roll)
            created_at = result.get('created_at')
            
            return {
                'id': result.get('id'),
                'roll': roll,
                'color': color,
                'created_at': created_at,
                'timestamp': self._parse_timestamp(created_at),
                'server_seed': result.get('server_seed'),
                'status': result.get('status')
            }
        except Exception as e:
            logger.error(f"Erro ao analisar resultado: {str(e)}")
            return {}
    
    def _get_color(self, roll):
        """
        Determina a cor com base no número sorteado.
        
        Args:
            roll (int): Número sorteado
            
        Returns:
            str: Cor correspondente (red, black, white)
        """
        if roll == 0:
            return 'white'
        elif 1 <= roll <= 7:
            return 'red'
        elif 8 <= roll <= 14:
            return 'black'
        else:
            return 'unknown'
    
    def _parse_timestamp(self, date_str):
        """
        Converte a string de data para timestamp.
        
        Args:
            date_str (str): String de data
            
        Returns:
            int: Timestamp em segundos
        """
        try:
            dt = datetime.strptime(date_str, "%Y-%m-%dT%H:%M:%S.%fZ")
            return int(dt.timestamp())
        except Exception:
            return int(time.time())