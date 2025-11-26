import pika
from typing import Callable
from config.settings import Config
from utils.logger import setup_logger

logger = setup_logger(__name__)

class RabbitMQService:
    """Handle RabbitMQ connection and consumption"""
    
    def __init__(self):
        self.connection = None
        self.channel = None
    
    def connect(self) -> bool:
        """Connect to RabbitMQ"""
        try:
            logger.info(f"Connecting to RabbitMQ: {Config.RABBITMQ_HOST}:{Config.RABBITMQ_PORT}, user:{Config.RABBITMQ_USER},pass:{Config.RABBITMQ_PASSWORD}")
            credentials = pika.PlainCredentials(
                Config.RABBITMQ_USER,
                Config.RABBITMQ_PASSWORD
            )
            
            parameters = pika.ConnectionParameters(
                host=Config.RABBITMQ_HOST,
                port=Config.RABBITMQ_PORT,
                virtual_host=Config.RABBITMQ_VHOST,
                credentials=credentials
            )
            
            self.connection = pika.BlockingConnection(parameters)
            self.channel = self.connection.channel()
            
            logger.info(f"Connected to RabbitMQ: {Config.RABBITMQ_HOST}:{Config.RABBITMQ_PORT}")
            return True
            
        except Exception as e:
            logger.error(f"RabbitMQ connection failed: {e}")
            return False
    
    def start_consuming(self, callback: Callable):
        """Start consuming messages from queue"""
        if not self.channel:
            if not self.connect():
                raise ConnectionError("Failed to connect to RabbitMQ")
        
        # Set QoS
        self.channel.basic_qos(prefetch_count=50)
        
        # Start consuming
        self.channel.basic_consume(
            queue=Config.RABBITMQ_QUEUE,
            on_message_callback=callback,
            auto_ack=False
        )
        
        logger.info(f"Waiting for messages on queue: {Config.RABBITMQ_QUEUE}")
        logger.info("Press Ctrl+C to stop")
        
        try:
            self.channel.start_consuming()
            logger.warning("Consumer stopped unexpectedly - connection may have been closed")
        except KeyboardInterrupt:
            logger.info("Stopping consumer...")
            self.stop()
    
    def stop(self):
        """Stop RabbitMQ connection"""
        try:
            if self.connection and not self.connection.is_closed:
                self.connection.close()
                logger.info("RabbitMQ connection closed")
        except Exception as e:
            logger.error(f"Error closing connection: {e}")

