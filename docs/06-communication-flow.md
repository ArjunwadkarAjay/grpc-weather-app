# gRPC Client-Server Communication Flow - Learning Notes

## High-Level Overview

```
┌────────────────────────────────────────────────────────────────┐
│                      COMMUNICATION FLOW                        │
└────────────────────────────────────────────────────────────────┘

    CLIENT                                              SERVER
      │                                                  │
      │  1. Create Channel                               │
      │     grpc.insecure_channel('localhost:50051')     │
      │                                                  │
      ├─2. Create Stub                                   │
      │   WeatherProviderStub(channel)                   │
      │                                                  │
      ├─3. Create Request                                │
      │   WeatherRequest(city="London")                 │
      │                                                  │
      ├─4. Call RPC Method ─────────────────────────────>│
      │   stub.GetWeather(request)                       │
      │                                                  │ 5. Receive & Process
      │                                                  │    GetWeather method called
      │                                                  │    Create response object
      │                                                  │
      │<─6. Send Response ────────────────────────────────┤
      │   WeatherResponse(temp, conditions)              │
      │                                                  │
      │  7. Receive Response                             │
      │     Deserialize from binary                      │
      │                                                  │
      │  8. Use Response                                 │
      │     Access response.temperature, etc.           │
      │                                                  │
```

## Detailed Step-by-Step Example

### Step 1-3: Client Setup

```python
# client.py
import grpc
import weather_pb2
import weather_pb2_grpc

# Step 1: Create channel (connection)
channel = grpc.insecure_channel('localhost:50051')

# Step 2: Create stub (client proxy)
stub = weather_pb2_grpc.WeatherProviderStub(channel)

# Step 3: Create request message
request = weather_pb2.WeatherRequest(city="London")
```

### Step 4: Client Sends Request

```python
# Client serializes the request to bytes and sends it
response = stub.GetWeather(request)
```

**Behind the scenes:**

```
WeatherRequest object:
{
  city: "London"
}
        ↓
(Protocol Buffer serialization)
        ↓
Binary data:
[0x0A, 0x06, 0x4C, 0x6F, 0x6E, 0x64, 0x6F, 0x6E]
        ↓
(Sent over HTTP/2 channel)
        ↓
Server receives bytes
```

### Step 5-6: Server Processing

```python
# server.py
import grpc
import weather_pb2
import weather_pb2_grpc

class WeatherService(weather_pb2_grpc.WeatherProviderServicer):
    
    def GetWeather(self, request, context):
        # Step 5: Server receives and deserializes request
        # request.city is now "London" (automatically deserialized)
        print(f"Server received: {request.city}")
        
        # Server processes the request
        city = request.city
        
        # Perform some logic (database lookup, API call, etc.)
        if city == "London":
            temperature = 15.2
            conditions = "Rainy"
        else:
            temperature = 25.0
            conditions = "Sunny"
        
        # Step 6: Create and send response
        response = weather_pb2.WeatherResponse(
            temperature=temperature,
            conditions=conditions
        )
        
        return response
```

**Server serialization:**

```
WeatherResponse object:
{
  temperature: 15.2,
  conditions: "Rainy"
}
        ↓
(Protocol Buffer serialization)
        ↓
Binary data:
[0x0D, 0x9A, 0x99, 0x77, 0x41, 0x12, 0x05, 0x52, 0x61, 0x69, 0x6E, 0x79]
        ↓
(Sent back over HTTP/2 channel)
        ↓
Client receives bytes
```

### Step 7-8: Client Receives Response

```python
# Client deserializes the response
response = stub.GetWeather(request)  # Now contains deserialized data

# Step 7: Client uses the response
print(f"Temperature: {response.temperature}")  # 15.2
print(f"Conditions: {response.conditions}")    # "Rainy"
```

## Complete End-to-End Example

### server.py
```python
import grpc
from concurrent import futures
import weather_pb2
import weather_pb2_grpc


class WeatherService(weather_pb2_grpc.WeatherProviderServicer):
    """Implements the gRPC service"""
    
    def GetWeather(self, request, context):
        print(f"[SERVER] Received request for city: {request.city}")
        
        # Simulate database lookup
        weather_data = {
            "London": (15.2, "Rainy"),
            "Tokyo": (22.5, "Sunny"),
            "New York": (18.0, "Cloudy")
        }
        
        temp, conditions = weather_data.get(
            request.city, 
            (0.0, "Unknown")
        )
        
        response = weather_pb2.WeatherResponse(
            temperature=temp,
            conditions=conditions
        )
        
        print(f"[SERVER] Sending response: {temp}°C, {conditions}")
        return response


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    weather_pb2_grpc.add_WeatherProviderServicer_to_server(
        WeatherService(), 
        server
    )
    server.add_insecure_port('[::]:50051')
    print("[SERVER] Starting on port 50051...")
    server.start()
    server.wait_for_termination()


if __name__ == '__main__':
    serve()
```

### client.py
```python
import grpc
import weather_pb2
import weather_pb2_grpc


def get_weather(city: str):
    print(f"[CLIENT] Requesting weather for: {city}")
    
    # Create channel
    with grpc.insecure_channel('localhost:50051') as channel:
        # Create stub
        stub = weather_pb2_grpc.WeatherProviderStub(channel)
        
        # Create request
        request = weather_pb2.WeatherRequest(city=city)
        
        # Call RPC method
        print(f"[CLIENT] Sending request...")
        response = stub.GetWeather(request)
        
        # Use response
        print(f"[CLIENT] Received response:")
        print(f"  Temperature: {response.temperature}°C")
        print(f"  Conditions: {response.conditions}")
        
        return response


if __name__ == '__main__':
    get_weather("London")
    print()
    get_weather("Tokyo")
    print()
    get_weather("Sydney")
```

### Execution Flow

**Terminal 1: Start Server**
```bash
$ python server.py
[SERVER] Starting on port 50051...
```

**Terminal 2: Run Client**
```bash
$ python client.py
[CLIENT] Requesting weather for: London
[CLIENT] Sending request...
[CLIENT] Received response:
  Temperature: 15.2°C
  Conditions: Rainy

[CLIENT] Requesting weather for: Tokyo
[CLIENT] Sending request...
[CLIENT] Received response:
  Temperature: 22.5°C
  Conditions: Sunny

[CLIENT] Requesting weather for: Sydney
[CLIENT] Sending request...
[CLIENT] Received response:
  Temperature: 0.0°C
  Conditions: Unknown
```

**Server Console (shows logs)**
```bash
[SERVER] Received request for city: London
[SERVER] Sending response: 15.2°C, Rainy
[SERVER] Received request for city: Tokyo
[SERVER] Sending response: 22.5°C, Sunny
[SERVER] Received request for city: Sydney
[SERVER] Sending response: 0.0°C, Unknown
```

## What Happens During Serialization

### Protocol Buffer Format

Protocol Buffers uses a **tagged binary format**:

```
Message: WeatherRequest { city: "London" }

Structure:
- Tag 1 (field number 1, string type)
- Length: 6 bytes
- Data: "London"

Binary representation:
0A (tag + wire type for string)
06 (length = 6 bytes)
4C 6F 6E 64 6F 6E (bytes for "London")
```

**Why this format?**
- **Compact** - Much smaller than JSON
- **Unambiguous** - Field numbers identify fields, not names
- **Backward compatible** - New fields don't break old clients
- **Fast** - Binary parsing is quick

### Comparison: JSON vs Protocol Buffers

**JSON (REST API):**
```json
{
  "city": "London",
  "temperature": 15.2,
  "conditions": "Rainy"
}
```
Size: ~70 bytes

**Protocol Buffers (gRPC):**
```
Binary data (example):
[0A, 06, 4C, 6F, 6E, 64, 6F, 6E, 0D, 9A, 99, 77, 41, 12, 05, 52, 61, 69, 6E, 79]
```
Size: ~20 bytes (-71% size reduction)

## Error Handling in Communication

### Server-Side Error

```python
# server.py
def GetWeather(self, request, context):
    if not request.city:
        # Send error back to client
        context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
        context.set_details("City field is required")
        return weather_pb2.WeatherResponse()
```

### Client-Side Error Handling

```python
# client.py
import grpc

try:
    response = stub.GetWeather(request)
except grpc.RpcError as e:
    print(f"Error Code: {e.code()}")
    print(f"Error Details: {e.details()}")
```

## Multiple Concurrent Requests

The server handles multiple clients simultaneously:

```
Client 1 ──┐
           │
Client 2 ──┼──> ServerThreadPool ──> WeatherService
           │       (max_workers=10)
Client 3 ──┘
```

Each request gets handled by a separate thread from the pool.

## Key Takeaways

1. **Serialization**: Request/response objects are automatically serialized to binary format
2. **HTTP/2**: Communication happens over HTTP/2 (multiplexed, efficient)
3. **Blocking**: Client calls are **synchronous** (wait for response)
4. **Concurrent**: Server handles multiple clients with thread pool
5. **Type Safety**: Message types are enforced by generated code
6. **Error Handling**: Errors flow through `context` object on server, `RpcError` exception on client
7. **Field Numbers**: Used for serialization, not field names - enables backward compatibility
