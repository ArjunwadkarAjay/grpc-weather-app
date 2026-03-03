# gRPC Client Implementation - Learning Notes

## Overview

A gRPC client:
1. Creates a connection (channel) to the server
2. Creates a stub (client-side proxy) from the channel
3. Calls RPC methods through the stub
4. Receives typed responses

## Client Architecture

```
┌────────────────────────────────────┐
│    Client Application              │
│                                    │
│  ┌──────────────────────────────┐  │
│  │   Stub (WeatherProviderStub) │  │
│  │   - GetWeather()             │  │
│  │   - GetForecast()            │  │
│  └──────────────────────────────┘  │
│           │                        │
│       Uses Channel                 │
│           │                        │
│  ┌──────────────────────────────┐  │
│  │  Channel: localhost:50051    │  │
│  │  Protocol: HTTP/2            │  │
│  └──────────────────────────────┘  │
└────────────────────────────────────┘
        │
        │ gRPC request
        │
    ┌───▼──────────────┐
    │  gRPC Server     │
    │  :50051          │
    └──────────────────┘
```

## Minimum Client Implementation

```python
import grpc
import weather_pb2
import weather_pb2_grpc

def get_weather(city: str):
    """Fetch weather for a city from the gRPC server"""
    
    # Step 1: Create a channel (connection) to the server
    with grpc.insecure_channel('localhost:50051') as channel:
        
        # Step 2: Create a stub (client-side service proxy)
        stub = weather_pb2_grpc.WeatherProviderStub(channel)
        
        # Step 3: Create a request object
        request = weather_pb2.WeatherRequest(city=city)
        
        # Step 4: Call the RPC method
        response = stub.GetWeather(request)
    
    # Step 5: Use the response
    print(f"Temperature in {city}: {response.temperature}°C")
    print(f"Conditions: {response.conditions}")
    
    return response

if __name__ == '__main__':
    get_weather("London")
```

## Detailed Breakdown

### 1. Create Channel

```python
channel = grpc.insecure_channel('localhost:50051')
```

**Components:**
- `grpc.insecure_channel()` - Creates an unencrypted connection (for development)
- `'localhost:50051'` - Server address and port
  - `localhost` - Server is on the same machine
  - `50051` - The port the server is listening on

**Using a context manager (recommended):**
```python
with grpc.insecure_channel('localhost:50051') as channel:
    # Use the channel
    # Automatically closes when exiting the block
```

**Without context manager:**
```python
channel = grpc.insecure_channel('localhost:50051')
try:
    # Use the channel
    pass
finally:
    channel.close()  # Must explicitly close
```

### 2. Create Stub

```python
stub = weather_pb2_grpc.WeatherProviderStub(channel)
```

**What is a stub?**
- Client-side proxy for the remote service
- Has methods matching the RPC definitions in your `.proto` file
- Methods are auto-generated
- When you call a method, it sends a gRPC request over the channel

**Example:**
- If `.proto` defines `rpc GetWeather`, the stub has `GetWeather()` method
- If `.proto` defines `rpc GetForecast`, the stub has `GetForecast()` method

### 3. Create Request

```python
request = weather_pb2.WeatherRequest(city="London")
```

**Components:**
- `weather_pb2.WeatherRequest` - Auto-generated message class
- `city="London"` - Set the field(s) defined in the proto message

**Multiple fields:**
```python
# If the proto message has multiple fields:
# message UserRequest {
#   string name = 1;
#   int32 age = 2;
# }

request = weather_pb2.UserRequest(name="Alice", age=30)
```

### 4. Call RPC Method

```python
response = stub.GetWeather(request)
```

**What happens:**
1. Client serializes the request to binary format (Protocol Buffers)
2. Sends it over the channel to the server
3. Server deserializes and processes
4. Server sends back a binary response
5. Client deserializes into a WeatherResponse object

**Synchronous (blocking):**
```python
response = stub.GetWeather(request)
# Waits here until response arrives
print(response.temperature)
```

### 5. Use Response

```python
print(response.temperature)   # Access fields like normal attributes
print(response.conditions)

# Create a dictionary (useful for JSON responses)
result = {
    "temperature": response.temperature,
    "conditions": response.conditions
}
```

## Advanced: Error Handling

```python
import grpc

def get_weather_safe(city: str):
    try:
        with grpc.insecure_channel('localhost:50051') as channel:
            stub = weather_pb2_grpc.WeatherProviderStub(channel)
            request = weather_pb2.WeatherRequest(city=city)
            response = stub.GetWeather(request)
            return response
    
    except grpc.RpcError as e:
        print(f"RPC Error: {e.code()}")
        print(f"Details: {e.details()}")
        # Handle specific error codes
        if e.code() == grpc.StatusCode.UNAVAILABLE:
            print("Server is unavailable")
        elif e.code() == grpc.StatusCode.INVALID_ARGUMENT:
            print("Invalid argument provided")
        return None
```

**Common gRPC Error Codes:**
- `UNAVAILABLE` - Server can't be reached
- `INVALID_ARGUMENT` - Bad input to server
- `INTERNAL` - Server-side error
- `DEADLINE_EXCEEDED` - Request took too long

## Advanced: Timeouts

```python
# Set a 5-second timeout for the RPC call
try:
    response = stub.GetWeather(request, timeout=5.0)
except grpc.RpcError as e:
    if e.code() == grpc.StatusCode.DEADLINE_EXCEEDED:
        print("Request timed out after 5 seconds")
```

## Advanced: Metadata (Headers)

**Sending metadata to server:**
```python
metadata = [
    ('authorization', 'Bearer token123'),
    ('user-id', '456')
]

response = stub.GetWeather(request, metadata=metadata)
```

**Receiving metadata from server:**
```python
response = stub.GetWeather(request)
# Some servers attach metadata to context
# Check server's context.send_initial_metadata()
```

## Advanced: Secure Connection (TLS)

```python
import grpc

# Load credentials (for production)
with open('/path/to/ca.crt', 'rb') as f:
    credentials = grpc.ssl_channel_credentials(f.read())

# Create secure channel
channel = grpc.secure_channel('example.com:50051', credentials)
stub = weather_pb2_grpc.WeatherProviderStub(channel)
```

## Streaming Requests (Advanced)

If server defines streaming RPC:

```protobuf
service WeatherProvider {
  rpc SubscribeToUpdates(CityRequest) returns (stream WeatherUpdate);
}
```

Client code:
```python
request = weather_pb2.CityRequest(city="London")

# Returns an iterator of responses
for update in stub.SubscribeToUpdates(request):
    print(f"Update: {update.temperature}")
```

## Integration with FastAPI

```python
from fastapi import FastAPI
import grpc
import weather_pb2
import weather_pb2_grpc

app = FastAPI()

@app.get("/weather/{city}")
def get_weather_api(city: str):
    """REST endpoint that calls gRPC service"""
    with grpc.insecure_channel('localhost:50051') as channel:
        stub = weather_pb2_grpc.WeatherProviderStub(channel)
        request = weather_pb2.WeatherRequest(city=city)
        response = stub.GetWeather(request)
    
    return {
        "city": city,
        "temperature": response.temperature,
        "conditions": response.conditions
    }
```

## Running the Client

**Ensure server is running first:**
```bash
# Terminal 1: Start server
python server.py

# Terminal 2: Run client
python client.py
```

Expected output:
```
Temperature in London: 25.5°C
Conditions: Cloudy
```

## Testing with grpcurl (Alternative)

```bash
# Install grpcurl
brew install grpcurl

# Test the server
grpcurl -plaintext \
  -d '{"city":"London"}' \
  localhost:50051 \
  weather.WeatherProvider/GetWeather
```

## Key Takeaways

1. **Channel** - The connection to the server
2. **Stub** - The client-side proxy with RPC methods
3. **Request** - Input message object created from proto definition
4. **Response** - Output message object returned from RPC call
5. Always use `with` statement or call `channel.close()` to clean up
6. RPC calls are **synchronous** (blocking) by default
7. Handle **exceptions** for network errors and server errors
8. Can optionally set **timeouts** and **metadata**
