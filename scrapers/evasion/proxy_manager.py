"""
Proxy rotation and health management
"""

import logging
import random
from typing import List, Optional
from datetime import datetime, timedelta
import requests

logger = logging.getLogger(__name__)


class ProxyManager:
    """
    Manages proxy pool with health checking and rotation
    """
    
    def __init__(self):
        self.proxies: List[str] = []
        self.proxy_health: dict = {}
        self.last_health_check = None
        self._load_proxies()
    
    def _load_proxies(self):
        """Load proxies from configuration or external source"""
        from api.core.config import settings
        import os
        
        # Load from file if exists
        proxy_file = settings.PROXY_LIST_FILE
        if os.path.exists(proxy_file):
            try:
                with open(proxy_file, 'r') as f:
                    self.proxies = [line.strip() for line in f if line.strip()]
                logger.info(f"Loaded {len(self.proxies)} proxies from file")
            except Exception as e:
                logger.error(f"Failed to load proxies from file: {e}")
        
        # Initialize health status for all proxies
        for proxy in self.proxies:
            self.proxy_health[proxy] = {
                "status": "active",
                "success_count": 0,
                "failure_count": 0,
                "last_check": None,
                "success_rate": 1.0
            }
    
    def get_random_proxy(self) -> Optional[str]:
        """
        Get a random healthy proxy
        
        Returns:
            Proxy URL or None if no proxies available
        """
        active_proxies = [
            proxy for proxy, health in self.proxy_health.items()
            if health["status"] == "active"
        ]
        
        if not active_proxies:
            logger.warning("No active proxies available")
            return None
        
        # Weight selection by success rate
        weights = [self.proxy_health[p]["success_rate"] for p in active_proxies]
        
        try:
            proxy = random.choices(active_proxies, weights=weights, k=1)[0]
            logger.debug(f"Selected proxy: {proxy}")
            return proxy
        except:
            return random.choice(active_proxies)
    
    def mark_proxy_success(self, proxy: str):
        """Mark a proxy as successful"""
        if proxy in self.proxy_health:
            self.proxy_health[proxy]["success_count"] += 1
            self._update_success_rate(proxy)
    
    def mark_proxy_failed(self, proxy: str):
        """Mark a proxy as failed"""
        if proxy in self.proxy_health:
            self.proxy_health[proxy]["failure_count"] += 1
            self._update_success_rate(proxy)
            
            # Ban proxy if failure rate is too high
            if self.proxy_health[proxy]["success_rate"] < 0.3:
                self.proxy_health[proxy]["status"] = "banned"
                logger.warning(f"Proxy {proxy} banned due to high failure rate")
    
    def _update_success_rate(self, proxy: str):
        """Calculate and update proxy success rate"""
        health = self.proxy_health[proxy]
        total = health["success_count"] + health["failure_count"]
        
        if total > 0:
            health["success_rate"] = health["success_count"] / total
    
    def check_all_proxies(self):
        """
        Check health of all proxies
        """
        logger.info("Starting proxy health check")
        
        test_url = "https://httpbin.org/ip"
        timeout = 10
        
        for proxy in self.proxies:
            try:
                proxies = {
                    "http": proxy,
                    "https": proxy
                }
                
                response = requests.get(test_url, proxies=proxies, timeout=timeout)
                
                if response.status_code == 200:
                    if self.proxy_health[proxy]["status"] == "banned":
                        self.proxy_health[proxy]["status"] = "active"
                        logger.info(f"Proxy {proxy} is now active")
                    
                    self.mark_proxy_success(proxy)
                else:
                    self.mark_proxy_failed(proxy)
                
            except Exception as e:
                logger.debug(f"Proxy {proxy} check failed: {e}")
                self.mark_proxy_failed(proxy)
            
            finally:
                self.proxy_health[proxy]["last_check"] = datetime.utcnow()
        
        self.last_health_check = datetime.utcnow()
        self._save_health_to_db()
        
        logger.info("Proxy health check completed")
    
    def _save_health_to_db(self):
        """Save proxy health status to MongoDB"""
        try:
            from pymongo import MongoClient
            from api.core.config import settings
            
            client = MongoClient(settings.mongo_url)
            db = client[settings.MONGO_DB]
            collection = db["proxy_health"]
            
            for proxy, health in self.proxy_health.items():
                collection.update_one(
                    {"proxy_url": proxy},
                    {"$set": {
                        "proxy_url": proxy,
                        "status": health["status"],
                        "success_rate": health["success_rate"],
                        "last_check": health["last_check"] or datetime.utcnow(),
                        "success_count": health["success_count"],
                        "failure_count": health["failure_count"]
                    }},
                    upsert=True
                )
            
            client.close()
            
        except Exception as e:
            logger.error(f"Failed to save proxy health to DB: {e}")
    
    def get_statistics(self) -> dict:
        """Get proxy pool statistics"""
        active = sum(1 for h in self.proxy_health.values() if h["status"] == "active")
        banned = sum(1 for h in self.proxy_health.values() if h["status"] == "banned")
        
        return {
            "total": len(self.proxies),
            "active": active,
            "banned": banned,
            "last_check": self.last_health_check.isoformat() if self.last_health_check else None
        }
