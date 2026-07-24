# game_logger.py
import logging
from logging.handlers import RotatingFileHandler
import json
import xml.etree.ElementTree as ET
from datetime import datetime


class GameLogger:
    def __init__(self, text_edit=None):
        self.text_edit = text_edit
        self.current_format = 'JSON'
        self.setup_logging()

    def setup_logging(self, level='INFO', format='JSON'):
        self.current_format = format
        self.logger = logging.getLogger('tower_defense')
        self.logger.setLevel(getattr(logging, level))

        if not hasattr(self, 'file_handler'):
            handler = RotatingFileHandler(
                'logs/game.log',
                maxBytes=1024 * 1024,
                backupCount=5
            )
            self.file_handler = handler
            self.logger.addHandler(handler)

        self.file_handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        ))

    def reconfigure(self, level, format):
        self.setup_logging(level, format)

    def log(self, message, level='INFO'):
        # Logowanie do konsoli i QTextEdit
        if self.text_edit:
            self.text_edit.append(f"[{level}] {message}")

        # Logowanie do pliku w wybranym formacie
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'level': level,
            'message': message
        }

        if self.current_format == 'JSON':
            with open('logs/game.json', 'a') as f:
                json.dump(log_entry, f)
                f.write('\n')
        elif self.current_format == 'XML':
            # Analogiczna implementacja dla XML
            pass
        # ... inne formaty