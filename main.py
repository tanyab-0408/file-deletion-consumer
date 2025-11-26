#!/usr/bin/env python3
import sys
from config.settings import Config
from utils.logger import setup_logger
from models.deletion_message import DeletionMessage
from services.rabbitmq_service import RabbitMQService
from services.deleter_factory import DeleterFactory
from services.tracker_service import DeletionTracker
import time

logger = setup_logger(__name__)

class DeletionService:
    """Main deletion service orchestrator"""
    
    def __init__(self):
        self.rabbitmq = RabbitMQService()
        self.deleter = DeleterFactory.create()
        self.tracker = DeletionTracker()
    
    def process_message(self, ch, method, properties, body):
        """Process deletion message"""
        try:
            # Parse message
            message_str = body.decode('utf-8')
            logger.info(f"Received message: {message_str}")
            
            msg = DeletionMessage.from_json(message_str)
            if not msg: return
            logger.info(f"Parsed: {msg}")
            
            # Check if should delete
            should_delete = self.tracker.should_delete(
                msg.fileid,
                msg.filepath,
                msg.service_counter,
                msg.total_counter
            )
            
            if should_delete:
                # Delete file
                logger.info(f"Deleting file: {msg.filepath}")
                success = self.deleter.delete_file(msg.filepath)
                
                if success:
                    logger.info(f"Successfully deleted: {msg.filepath}")
                    ch.basic_ack(delivery_tag=method.delivery_tag)
                elif not self.deleter.file_exists(msg.filepath):
                    logger.warning(f"File already gone, acknowledging: {msg.filepath}")
                    ch.basic_ack(delivery_tag=method.delivery_tag)
                else:
                    logger.error(f"Failed to delete existing file: {msg.filepath}")
                    ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
            else:
                # Not ready to delete yet
                logger.info(f"Not ready to delete: {msg.fileid} - {self.tracker.get_status(msg.fileid)}")
                ch.basic_ack(delivery_tag=method.delivery_tag)
                
        except Exception as e:
            logger.error(f"Error processing message: {e}", exc_info=True)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
    
    def run(self):
        """Start the deletion service"""
        logger.info("=" * 60)
        logger.info("Starting Deletion Service")
        logger.info("=" * 60)
        
        # Validate config
        try:
            Config.validate()
        except ValueError as e:
            logger.error(f"Configuration error: {e}")
            sys.exit(1)
        
        # Connect to file system
        if not self.deleter.connect():
            logger.error("Failed to connect to file system. Exiting.")
            sys.exit(1)
        
        # Keep trying to consume with reconnection
        while True:
            try:
                logger.info("Starting message consumer...")
                self.rabbitmq.start_consuming(self.process_message)
                
                # If we get here, connection was closed
                logger.warning("Connection closed. Reconnecting in 5 seconds...")
                time.sleep(5)
                
                # Reconnect
                self.rabbitmq.connection = None
                self.rabbitmq.channel = None
                
            except KeyboardInterrupt:
                logger.info("Shutting down...")
                break
            except Exception as e:
                logger.error(f"Error in consumer: {e}", exc_info=True)
                logger.info("Reconnecting in 10 seconds...")
                time.sleep(10)
        
        # Cleanup
        self.deleter.disconnect()
        self.rabbitmq.stop()
        logger.info("Deletion Service stopped")

if __name__ == "__main__":
    service = DeletionService()
    service.run()
