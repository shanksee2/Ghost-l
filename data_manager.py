"""
GHOST LINK PRO — Thread-Safe Data Manager
Atomic file operations with asyncio-compatible locking.
"""

import json
import os
import threading
import time
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from contextlib import contextmanager

@dataclass
class Link:
    id: str
    template: str
    domain: str
    slug: str
    created_by: int
    created_at: str
    clicks: int = 0
    active: bool = True

@dataclass
class Victim:
    link_id: str
    data: Dict[str, Any]
    ip: str
    user_agent: str
    time: str
    notified: bool = False

class AtomicDataManager:
    """Thread-safe JSON persistence with atomic writes."""
    
    def __init__(self, filename: str):
        self.filename = filename
        self._lock = threading.RLock()
        self._cache: Dict = {}
        self._dirty = False
        self._last_save = 0
        self._load()
    
    def _load(self) -> None:
        """Load data from disk."""
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r', encoding='utf-8') as f:
                    self._cache = json.load(f)
            except (json.JSONDecodeError, IOError):
                self._cache = self._init_structure()
        else:
            self._cache = self._init_structure()
    
    def _init_structure(self) -> Dict:
        return {'links': {}, 'victims': [], 'pending': []}
    
    def _atomic_save(self) -> None:
        """Atomic file write using temp file + rename."""
        temp_file = f"{self.filename}.tmp"
        try:
            with open(temp_file, 'w', encoding='utf-8') as f:
                json.dump(self._cache, f, ensure_ascii=False, indent=2)
            os.replace(temp_file, self.filename)
            self._dirty = False
            self._last_save = time.time()
        except Exception:
            if os.path.exists(temp_file):
                os.remove(temp_file)
            raise
    
    @contextmanager
    def _transaction(self):
        """Context manager for atomic operations."""
        with self._lock:
            yield
            self._dirty = True
            # Auto-save every 5 seconds max
            if time.time() - self._last_save > 5:
                self._atomic_save()
    
    def create_link(self, link: Link) -> None:
        with self._transaction():
            self._cache['links'][link.id] = asdict(link)
    
    def get_link(self, link_id: str) -> Optional[Link]:
        with self._lock:
            data = self._cache['links'].get(link_id)
            return Link(**data) if data else None
    
    def get_link_by_slug(self, slug: str) -> Optional[Link]:
        with self._lock:
            for link_data in self._cache['links'].values():
                if link_data.get('slug') == slug:
                    return Link(**link_data)
            return None
    
    def add_victim(self, victim: Victim) -> int:
        with self._transaction():
            idx = len(self._cache['victims'])
            self._cache['victims'].append(asdict(victim))
            self._cache['pending'].append({
                'victim_index': idx,
                'link_id': victim.link_id
            })
            # Update click count
            if victim.link_id in self._cache['links']:
                self._cache['links'][victim.link_id]['clicks'] += 1
            return idx
    
    def get_pending(self) -> List[Dict]:
        with self._lock:
            return self._cache['pending'].copy()
    
    def clear_pending(self) -> None:
        with self._transaction():
            self._cache['pending'] = []
    
    def get_stats(self, user_id: int) -> Dict:
        with self._lock:
            links = [l for l in self._cache['links'].values() if l['created_by'] == user_id]
            victims = []
            for v in self._cache['victims']:
                link = self._cache['links'].get(v['link_id'])
                if link and link['created_by'] == user_id:
                    victims.append(v)
            
            return {
                'total_links': len(links),
                'active_links': sum(1 for l in links if l['active']),
                'total_victims': len(victims),
                'total_clicks': sum(l['clicks'] for l in links),
                'recent_victims': victims[-10:]
            }
    
    def get_all_links(self, user_id: int) -> List[Dict]:
        with self._lock:
            return [l for l in self._cache['links'].values() if l['created_by'] == user_id]
    
    def force_save(self) -> None:
        with self._lock:
            if self._dirty:
                self._atomic_save()

# Singleton instance
from config import Config
data_manager = AtomicDataManager(Config.DATA_FILE)