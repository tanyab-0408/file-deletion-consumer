from typing import Dict, Tuple
from utils.logger import setup_logger

logger = setup_logger(__name__)

class DeletionTracker:
    """Track file deletion acknowledgments"""
    
    def __init__(self):
        # Key: fileid, Value: (ack_count, total_counter, filepath)
        self._tracker: Dict[str, Tuple[int, int, str]] = {}
    
    def should_delete(self, fileid: str, filepath: str, service_counter: int, total_counter: int) -> bool:
        """
        Check if file should be deleted
        
        Returns:
            True if ready to delete, False otherwise
        """
        # Immediate deletion if only one service
        if total_counter == 1:
            logger.info(f"Immediate deletion: {fileid} (total_counter=1)")
            return True
        
        # Track acknowledgments
        if fileid not in self._tracker:
            # First acknowledgment
            self._tracker[fileid] = (1, total_counter, filepath)
            logger.info(f"Tracking started: {fileid} (1/{total_counter})")
            return False
        
        # Increment acknowledgment count
        ack_count, stored_total, stored_path = self._tracker[fileid]
        ack_count += 1
        self._tracker[fileid] = (ack_count, stored_total, stored_path)
        
        logger.info(f"Tracking updated: {fileid} ({ack_count}/{stored_total})")
        
        # Check if all services acknowledged
        if ack_count >= stored_total:
            logger.info(f"All services acknowledged: {fileid} - Ready to delete")
            # Clean up tracker
            del self._tracker[fileid]
            return True
        
        return False
    
    def get_status(self, fileid: str) -> str:
        """Get tracking status for a file"""
        if fileid not in self._tracker:
            return "Not tracked"
        ack_count, total_counter, _ = self._tracker[fileid]
        return f"{ack_count}/{total_counter} services acknowledged"
    
    def get_all_tracked(self) -> Dict[str, Tuple[int, int, str]]:
        """Get all tracked files"""
        return self._tracker.copy()
