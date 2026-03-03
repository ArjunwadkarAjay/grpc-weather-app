# gRPC Server Implementation - Learning Notes

## Overview

A gRPC server:
1. Receives requests from clients
2. Processes them (using the RPC method implementations)
3. Sends back responses
4. Runs continuously until terminated

## Server Architecture

```
┌─────────────────────────────────────────┐
│        gRPC Server (ThreadPoolExecutor) │
│                                         │
│  Listens on: localhost:50051            │
│  Protocol: HTTP/2                       │
│  Port: 50051 (standard gRPC port)       │
│                                         │
│  ┌──────────────────────────────────┐  │
│  │  WeatherProviderServicer         │  │
│  │  - GetWeather(request, context)  │  │
│  └──────────────────────────────────┘  │
└─────────────────────────────────────────┘
       ▲
       │ Client requests
       │
    Channel
```

## Minimum Server Implementation

```python
import grpc
from concurrent import futures
import weather_pb2
import weather_pb2_grpc

# Step 1: Create a class that implements the service
class WeatherService(weather_pb2_grpc.WeatherProviderServicer):
    """Implements the WeatherProvider gRPC service"""
    
    def GetWeather(self, request, context):
        """Handle GetWeather RPC calls
        
        Args:
            request: WeatherRequest object with 'city' field
            context: gRPC context (metadata, etc.)
        
        Returns:
            WeatherResponse object with temperature and conditions
        """
        print(f"Received request for city: {request.city}")
        
        # Your business logic here
        temperature = 25.5
        conditions = "Cloudy"
        
        # Return a response object
        return weather_pb2.WeatherResponse(
            temperature=temperature,
            conditions=conditions
        )

# Step 2: Create and start the server
def serve():
    # Create a gRPC server with a thread pool
    # max_workers=10 means up to 10 concurrent requests
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    
    # Register the service implementation
    weather_pb2_grpc.add_WeatherProviderServicer_to_server(
        WeatherService(), 
        server
    )
    
    # Bind the server to a port
    server.add_insecure_port('[::]:50051')
    
    # Start the server
    server.start()
    print("gRPC Server started on port 50051...")
    
    # Keep the server running
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        print("Shutting down server...")
        server.stop(0)

if __name__ == '__main__':
    serve()
```

## Detailed Breakdown

### 1. Inherit from Servicer

```python
class WeatherService(weather_pb2_grpc.WeatherProviderServicer):
```

- The `WeatherProviderServicer` is auto-generated from your `.proto` file
- It's an abstract base class with abstract methods you must implement
- Inheriting from it ensures you implement all required RPC methods

### 2. Implement RPC Methods

```python
def GetWeather(self, request, context):
    return weather_pb2.WeatherResponse(temperature=25.5, conditions="Cloudy")
```

**Parameters:**
- `request` - The input message (WeatherRequest in this case)
  - Has the fields defined in your proto: `request.city`
- `context` - gRPC context object
  - Access metadata: `context.invocation_metadata()`
  - Set output metadata: `context.send_initial_metadata()`
  - Set status/code: `context.set_code()`, `context.set_details()`

**Return value:**
- Must return an instance of the response message type
- For WeatherProvider.GetWeather, must return `WeatherResponse`

### 3. Create Server with Thread Pool

```python
server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
```

**Components:**
- `grpc.server()` - Creates a gRPC server instance
- `futures.ThreadPoolExecutor(max_workers=10)` - Worker pool for handling concurrent requests
  - `max_workers=10` - Maximum 10 concurrent requests at a time
  - More workers = higher concurrency but more memory usage

### 4. Register Service

```python
weather_pb2_grpc.add_WeatherProviderServicer_to_server(
    WeatherService(),      # Your service implementation instance
    server                 # The gRPC server
)
```

- This function (auto-generated) tells the server how to route incoming requests
- Links the service definition (from proto) to your implementation

### 5. Bind to Port

```python
server.add_insecure_port('[::]:50051')
```

**Components:**
- `[::]:` - Listen on all IPv6 addresses (and IPv4 via dual-stack)
- `50051` - Standard gRPC port (can be any port, but 50051 is convention)
- `insecure` - No TLS encryption (for development; use `add_secure_port()` for production)

### 6. Start and Run

```python
server.start()
server.wait_for_termination()
```

- `server.start()` - Start listening and processing requests
- `server.wait_for_termination()` - Block until server shuts down

## Error Handling with Context

```python
def GetWeather(self, request, context):
    if not request.city:
        # Set error status
        context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
        context.set_details("City cannot be empty")
        return weather_pb2.WeatherResponse()
    
    # Normal handling
    return weather_pb2.WeatherResponse(temperature=25.5)
```

## Multiple RPC Methods

If your service has multiple RPCs in the `.proto`:

```protobuf
service WeatherProvider {
  rpc GetWeather(WeatherRequest) returns (WeatherResponse);
  rpc GetForecast(CityRequest) returns (ForecastResponse);
  rpc SubscribeToUpdates(CityRequest) returns (stream WeatherUpdate);
}
```

Implement all in your service class:

```python
class WeatherService(weather_pb2_grpc.WeatherProviderServicer):
    
    def GetWeather(self, request, context):
        return weather_pb2.WeatherResponse(...)
    
    def GetForecast(self, request, context):
        return weather_pb2.ForecastResponse(...)
    
    def SubscribeToUpdates(self, request, context):
        # Streaming responses
        for update in get_updates():
            yield weather_pb2.WeatherUpdate(...)
```

## Running the Server

```bash
python server.py
```

Output:
```
gRPC Server started on port 50051...
```

Server runs until:
- `Ctrl+C` (KeyboardInterrupt)
- Explicit `server.stop()`
- Process termination

## Testing if Server is Running

```bash
# In another terminal
python -c "import grpc; print(grpc.__version__)"

# Or use a simple client
python client.py
```

## Production Considerations

### 1. Secure Communication (TLS)

```python
credentials = grpc.ssl_server_credentials([
    ('/path/to/cert.pem', '/path/to/key.pem')
])

server.add_secure_port('[::]:50051', credentials)
```

### 2. Graceful Shutdown

```python
import signal

def signal_handler(sig, frame):
    print("Shutting down gracefully...")
    server.stop(grace_period=5)

signal.signal(signal.SIGTERM, signal_handler)
```

### 3. Logging

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def GetWeather(self, request, context):
    logger.info(f"Weather request for: {request.city}")
    return weather_pb2.WeatherResponse(...)
```

## Key Takeaways

1. Server **inherits** from the Servicer class (auto-generated)
2. **Implement** each RPC method from your `.proto` service
3. Each RPC method receives `request` and `context` parameters
4. Must **return** the correct response message type
5. Create server with **ThreadPoolExecutor** for concurrent handling
6. **Register** your service with the server
7. **Bind** to a port using `add_insecure_port()` or `add_secure_port()`
8. Call `server.start()` and `server.wait_for_termination()` to run
