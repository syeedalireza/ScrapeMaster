"""
Unit tests for ProxyManager
"""

import pytest
from scrapers.evasion.proxy_manager import ProxyManager


class TestProxyManager:
    """Test suite for ProxyManager"""
    
    def test_initialization(self):
        """Test ProxyManager initializes correctly"""
        manager = ProxyManager()
        assert isinstance(manager, ProxyManager)
        assert isinstance(manager.proxies, list)
        assert isinstance(manager.proxy_health, dict)
    
    def test_get_random_proxy_with_no_proxies(self):
        """Test get_random_proxy returns None when no proxies available"""
        manager = ProxyManager()
        manager.proxies = []
        manager.proxy_health = {}
        
        proxy = manager.get_random_proxy()
        assert proxy is None
    
    def test_mark_proxy_success(self):
        """Test marking proxy as successful"""
        manager = ProxyManager()
        proxy_url = "http://test-proxy:8080"
        manager.proxies = [proxy_url]
        manager.proxy_health[proxy_url] = {
            "status": "active",
            "success_count": 0,
            "failure_count": 0,
            "success_rate": 1.0
        }
        
        manager.mark_proxy_success(proxy_url)
        
        assert manager.proxy_health[proxy_url]["success_count"] == 1
    
    def test_mark_proxy_failed(self):
        """Test marking proxy as failed"""
        manager = ProxyManager()
        proxy_url = "http://test-proxy:8080"
        manager.proxies = [proxy_url]
        manager.proxy_health[proxy_url] = {
            "status": "active",
            "success_count": 0,
            "failure_count": 0,
            "success_rate": 1.0
        }
        
        manager.mark_proxy_failed(proxy_url)
        
        assert manager.proxy_health[proxy_url]["failure_count"] == 1
