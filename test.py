import pika
import json

# Connection parameters (same as your .env) '09myWb0NgkjeSGqMvVTt'
credentials = pika.PlainCredentials('u.ftp213.pulse.admin', '192.168.10.213')
parameters = pika.ConnectionParameters(
    host='localhost',
    port=5672,
    virtual_host='pulse',
    credentials=credentials
)

# The error queue name - you'll need to find out what it's called
# It's probably something like: q.pulse.error.file.ftp213
ERROR_QUEUE = 'q.pulse.error.file.ftp213'  # Update this with actual queue name

# Connect
connection = pika.BlockingConnection(parameters)
channel = connection.channel()

print(f"Waiting for messages on queue: {ERROR_QUEUE}")
print("Press CTRL+C to exit\n")

def callback(ch, method, properties, body):
    try:
        message = body.decode('utf-8')
        print(f"Received message:")
        print(f"  Raw: {message}")
        
        # Try to parse as JSON
        try:
            data = json.loads(message)
            print(f"  Parsed JSON: {json.dumps(data, indent=2)}")
        except:
            print("  (Not valid JSON)")
        
        print("-" * 80)
        
        # Acknowledge the message
        ch.basic_ack(delivery_tag=method.delivery_tag)
        
    except Exception as e:
        print(f"Error processing message: {e}")

# Start consuming directly from queue
channel.basic_consume(queue=ERROR_QUEUE, on_message_callback=callback, auto_ack=False)

try:
    channel.start_consuming()
except KeyboardInterrupt:
    print("\nStopping...")
    channel.stop_consuming()
    connection.close()
