from dataclasses import dataclass
import json
from typing import Optional
from utils.logger import setup_logger

logger = setup_logger(__name__)


@dataclass
class DeletionMessage:
    filepath: str
    fileid: str
    service_counter: int
    total_counter: int
    timestamp: int
    
    @classmethod
    def from_json(cls, json_str: str) -> Optional['DeletionMessage']:
        """Parse JSON message, returns None if invalid"""
        try:
            data = json.loads(json_str)
            
            # Validate required field exists
            if 'filepath' not in data:
                logger.warning(f"Invalid message - missing FilePath: {data}")
                return None
            
            return cls(
                filepath=data['filepath'],
                fileid=data.get('fileid', ''),
                service_counter=data.get('service_counter', 0),
                total_counter=data.get('total_counter', 0),
                timestamp=data.get('timestamp', 0)
            )
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON: {e}")
            return None
        except Exception as e:
            logger.error(f"Error parsing message: {e}")
            return None

    
    def should_delete_immediately(self) -> bool:
        """Check if file should be deleted immediately"""
        return self.total_counter == 1
    
    def __repr__(self):
        return f"DeletionMessage(fileid={self.fileid}, counter={self.service_counter}/{self.total_counter})"
