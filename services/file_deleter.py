from abc import ABC, abstractmethod

class FileDeleter(ABC):
    """Abstract base class for file deletion"""
    
    @abstractmethod
    def connect(self) -> bool:
        """Connect to file system/server"""
        pass
    
    @abstractmethod
    def disconnect(self):
        """Disconnect from file system/server"""
        pass
    
    @abstractmethod
    def delete_file(self, filepath: str) -> bool:
        """Delete file"""
        pass
    
    @abstractmethod
    def file_exists(self, filepath: str) -> bool:
        """Check if file exists"""
        pass
