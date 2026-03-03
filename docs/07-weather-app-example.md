# Weather App Example - Complete Walkthrough

## Project Structure

```
grpc-weather-app/
├── weather.proto              # Service and message definitions
├── weather_pb2.py             # Generated: message classes
├── weather_pb2_grpc.py        # Generated: service classes
├── server.py                  # gRPC server implementation
├── client.py                  # gRPC client (REST wrapper)
└── docs/                       # Learning notes
```

## Step 1: Define Proto (weather.proto)

```protobuf
syntax = "proto3";

package weather;

// The request: Asking for a city's weather
message WeatherRequest {
  string city = 1;
}

// The response: Getting the temperature
message WeatherResponse {
  float temperature = 1;
  string conditions = 2;
}

// The Service: The actual "action" we can perform
service WeatherProvider {
  rpc GetWeather (WeatherRequest) returns (WeatherResponse);
}
```

**What this defines:**
- `WeatherRequest` - Input message with a `city` string field
- `WeatherResponse` - Output message with `temperature` and `conditions` fields
- `WeatherProvider` service with one RPC method `GetWeather`

## Step 2: Generate Code

```bash
python -m grpc_tools.protoc \
  -I. \
  --python_out=. \
  --grpc_python_out=. \
  weather.proto
```

**Output:**
- `weather_pb2.py` - Generated message classes
- `weather_pb2_grpc.py` - Generated service classes

## Step 3: Implement Server (server.py)

```python
import grpc
from concurrent import futures
import weather_pb2
import weather_pb2_grpc

# Implementation of the service
class WeatherService(weather_pb2_grpc.WeatherProviderServicer):
    """Implements the WeatherProvider service defined in weather.proto"""
    
    def GetWeather(self, request, context):
        """
        Handles the GetWeather RPC call.
        
        Args:
            request: WeatherRequest with city name
            context: gRPC context for metadata, error handling
            
        Returns:
            WeatherResponse with temperature and conditions
        """
        print(f"Received request for city: {request.city}")
        
        # In a real app, this would query a database or weather API
        # For demo, we hardcode some data
        return weather_pb2.WeatherResponse(
            temperature=25.5,
            conditions="Cloudy"
        )


def serve():
    """Start the gRPC server"""
    # Create server with thread pool for concurrent requests
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    
    # Register the service implementation
    weather_pb2_grpc.add_WeatherProviderServicer_to_server(WeatherService(), server)
    
    # Bind to port
    server.add_insecure_port('[::]:50051')  # Standard gRPC port
    
    print("gRPC Server started on port 50051...")
    server.start()

    try:
        # Keep server running until interrupted
        server.wait_for_termination()
    except KeyboardInterrupt:
        print("Shutting down gRPC server...")
        server.stop(0)


if __name__ == '__main__':
    serve()
```

**Key Points:**
- `WeatherService` **inherits** from `WeatherProviderServicer` (auto-generated)
- `GetWeather` method **must match** the proto definition (takes request, returns response)
- Server uses **ThreadPoolExecutor** for concurrent request handling
- Server listens on **port 50051** (standard for gRPC)

## Step 4: Implement Client (client.py)

```python
from fastapi import FastAPI
import grpc
import weather_pb2
import weather_pb2_grpc

app = FastAPI()

@app.get("/weather/{city}")
def get_weather_report(city: str):
    """REST endpoint that calls the gRPC service"""
    
    # Create connection to gRPC server
    with grpc.insecure_channel('localhost:50051') as channel:
        # Create client stub
        stub = weather_pb2_grpc.WeatherProviderStub(channel)
        
        # Create request message
        request = weather_pb2.WeatherRequest(city=city)
        
        # Call the RPC method (synchronous call)
        response = stub.GetWeather(request)
    
    # Convert gRPC response to JSON for REST API
    return {
        "city": city,
        "temperature": response.temperature,
        "conditions": response.conditions
    }
```

**Key Points:**
- Client **creates a channel** to the server (localhost:50051)
- Client creates a **stub** (proxy) for making calls
- Client **creates a request** object with input data
- Client **calls the stub method** (this sends the request to server)
- Response is automatically **deserialized** from binary format
- REST API wraps the gRPC call for HTTP clients

## Step 5: Run the Application

### Terminal 1: Start gRPC Server

```bash
python server.py
```

Output:
```
gRPC Server started on port 50051...
```

### Terminal 2: Start REST Client Server

```bash
pip install fastapi uvicorn
uvicorn client:app --reload
```

Output:
```
Uvicorn running on http://127.0.0.1:8000
Press CTRL+C to quit
```

### Terminal 3: Test the API

```bash
curl http://localhost:8000/weather/London
```

Response:
```json
{
  "city": "London",
  "temperature": 25.5,
  "conditions": "Cloudy"
}
```

## How It All Works Together

### Request Flow

```
1. Browser/Client
   ↓ HTTP GET /weather/London
   ↓
2. FastAPI Server (client.py)
   - Receives REST request
   - Extracts city parameter: "London"
   - Creates grpc.Channel to localhost:50051
   - Creates WeatherProviderStub
   ↓
3. gRPC Client
   - Creates WeatherRequest(city="London")
   - Serializes to binary format
   - Sends over HTTP/2 to server
   ↓
4. gRPC Server (server.py)
   - Receives binary data
   - Deserializes to WeatherRequest
   - Calls GetWeather method
   - Creates WeatherResponse
   - Serializes response to binary
   - Sends back
   ↓
5. gRPC Client
   - Receives binary response
   - Deserializes to WeatherResponse
   ↓
6. FastAPI Server
   - Receives response.temperature and response.conditions
   - Converts to dictionary
   - Returns JSON response
   ↓
7. Browser/Client
   ↓ JSON response
```

## Object Flow Example

### Client creates request:
```python
request = weather_pb2.WeatherRequest(city="London")
# Object: WeatherRequest {
#   city: "London"
# }
```

### Serialization (automatically by gRPC):
```
Binary: [0x0A, 0x06, 0x4C, 0x6F, 0x6E, 0x64, 0x6F, 0x6E]
        (Tag) (Len) (L    o    n    d    o    n)
```

### Server deserializes:
```python
def GetWeather(self, request, context):
    # request.city is now "London" (automatically deserialized)
```

### Server creates response:
```python
return weather_pb2.WeatherResponse(
    temperature=25.5,
    conditions="Cloudy"
)
# Object: WeatherResponse {
#   temperature: 25.5
#   conditions: "Cloudy"
# }
```

### Client uses response:
```python
response = stub.GetWeather(request)
# response.temperature = 25.5
# response.conditions = "Cloudy"
```

## Enhancing the Example

### 1. Add Real Weather Data

```python
# server.py
class WeatherService(weather_pb2_grpc.WeatherProviderServicer):
    
    # Hardcoded weather data (in real app, query API or database)
    WEATHER_DATA = {
        "London": {"temperature": 15.2, "conditions": "Rainy"},
        "Tokyo": {"temperature": 22.5, "conditions": "Sunny"},
        "New York": {"temperature": 18.0, "conditions": "Cloudy"},
        "Sydney": {"temperature": 28.0, "conditions": "Sunny"},
    }
    
    def GetWeather(self, request, context):
        city = request.city
        
        if city in self.WEATHER_DATA:
            data = self.WEATHER_DATA[city]
            return weather_pb2.WeatherResponse(
                temperature=data["temperature"],
                conditions=data["conditions"]
            )
        else:
            # Handle unknown city
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details(f"Weather data for {city} not found")
            return weather_pb2.WeatherResponse()
```

### 2. Add Error Handling in Client

```python
# client.py
from fastapi import HTTPException
import grpc

@app.get("/weather/{city}")
def get_weather_report(city: str):
    try:
        with grpc.insecure_channel('localhost:50051') as channel:
            stub = weather_pb2_grpc.WeatherProviderStub(channel)
            request = weather_pb2.WeatherRequest(city=city)
            response = stub.GetWeather(request)
        
        return {
            "city": city,
            "temperature": response.temperature,
            "conditions": response.conditions
        }
    
    except grpc.RpcError as e:
        if e.code() == grpc.StatusCode.NOT_FOUND:
            raise HTTPException(status_code=404, detail=e.details())
        else:
            raise HTTPException(status_code=500, detail="Server error")
```

### 3. Add Logging

```python
# server.py
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WeatherService(weather_pb2_grpc.WeatherProviderServicer):
    def GetWeather(self, request, context):
        logger.info(f"Weather request for: {request.city}")
        # ... implementation
```

## Architecture Diagram

```
┌──────────────────────────┐
│  Browser / HTTP Client   │
└────────────┬─────────────┘
             │ HTTP REST
             │ GET /weather/London
             ↓
┌──────────────────────────┐
│   FastAPI Server         │ ← client.py
│  (REST to gRPC Bridge)   │
├──────────────────────────┤
│ - HTTP endpoint handler  │
│ - Parse request          │
│ - Call gRPC service      │
│ - Return JSON response   │
└────────────┬─────────────┘
             │ gRPC
             │ GetWeather(WeatherRequest)
             ↓
┌──────────────────────────┐
│  Pure gRPC Server        │ ← server.py
│  :50051                  │
├──────────────────────────┤
│ - WeatherService         │
│ - GetWeather() impl      │
│ - Returns binary data    │
└──────────────────────────┘
```

## Testing the Weather App

### Test 1: Known City
```bash
curl http://localhost:8000/weather/London
# Returns: {"city": "London", "temperature": 15.2, "conditions": "Rainy"}
```

### Test 2: Unknown City
```bash
curl http://localhost:8000/weather/UnknownCity
# Returns: 404 Not Found
```

### Test 3: Multiple Requests (Concurrency)
Run multiple curl commands simultaneously; server handles all due to ThreadPoolExecutor.

## Key Concepts Demonstrated

1. **Proto Definition** - Service and message definitions
2. **Code Generation** - Auto-generated stubs and servicers
3. **Server Implementation** - Inheriting from servicer, implementing RPC methods
4. **Client Implementation** - Creating channels, stubs, making RPC calls
5. **Serialization** - Automatic binary protocol buffer serialization
6. **Error Handling** - gRPC status codes and client exception handling
7. **REST Bridge** - Wrapping gRPC in REST API
8. **Concurrency** - Server handling multiple concurrent requests

## Next Steps

1. Add more RPC methods to the proto file
2. Implement streaming (server streaming or bidirectional)
3. Add TLS security for production
4. Connect to a real database
5. Deploy to cloud (Docker, Kubernetes)
