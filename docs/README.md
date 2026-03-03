# gRPC Learning Notes

Complete learning documentation about **gRPC** (Google Remote Procedure Call) framework, with practical examples from the Weather App project.

## 📚 Contents

### [01-grpc-basics.md](01-grpc-basics.md)
**Introduction to gRPC**
- What is gRPC and why use it?
- Comparison with REST and other approaches
- Core concepts: RPC, services, messages, stubs, servicers
- Installation requirements

### [02-protocol-buffers.md](02-protocol-buffers.md)
**Understanding Protocol Buffers**
- `.proto` file format and syntax
- Message definitions and field numbers
- Service definitions
- Data types (int, string, float, bool, etc.)
- Repeated fields and optional fields
- Nested messages and comments

### [03-code-generation.md](03-code-generation.md)
**Compiling .proto Files**
- Command-line tool usage: `grpc_tools.protoc`
- Understanding generated files (`*_pb2.py`, `*_pb2_grpc.py`)
- Message class generation
- Stub and servicer generation
- Integration with your code
- Regenerating after changes

### [04-server-implementation.md](04-server-implementation.md)
**Building a gRPC Server**
- Server architecture and components
- Creating a service class
- Implementing RPC methods
- ThreadPoolExecutor for concurrency
- Registering services
- Binding to ports
- Error handling with context
- Production considerations (TLS, logging, graceful shutdown)

### [05-client-implementation.md](05-client-implementation.md)
**Building a gRPC Client**
- Client architecture
- Creating and managing channels
- Stub creation
- Making RPC calls
- Receiving and using responses
- Error handling
- Timeouts and metadata
- Integration with REST frameworks (FastAPI)
- Testing tools (grpcurl)

### [06-communication-flow.md](06-communication-flow.md)
**How Client and Server Interact**
- Step-by-step request-response flow
- Serialization and deserialization (Protocol Buffers format)
- Complete end-to-end examples
- Comparison of JSON vs Protocol Buffers
- Error handling in communication
- Concurrent request handling

### [07-weather-app-example.md](07-weather-app-example.md)
**Complete Weather App Walkthrough**
- Proto file definition
- Code generation
- Server implementation
- Client implementation (FastAPI REST wrapper)
- Running the application
- How all components work together
- Enhancing the example
- Testing and verification

## 🎯 Quick Start

### 1. Define Your Service (weather.proto)
```protobuf
syntax = "proto3";
package weather;

message WeatherRequest { string city = 1; }
message WeatherResponse { float temperature = 1; string conditions = 2; }

service WeatherProvider {
  rpc GetWeather(WeatherRequest) returns (WeatherResponse);
}
```

### 2. Generate Code
```bash
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. weather.proto
```

### 3. Implement Server
```python
import grpc
from concurrent import futures
import weather_pb2
import weather_pb2_grpc

class WeatherService(weather_pb2_grpc.WeatherProviderServicer):
    def GetWeather(self, request, context):
        return weather_pb2.WeatherResponse(temperature=25.5, conditions="Cloudy")

server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
weather_pb2_grpc.add_WeatherProviderServicer_to_server(WeatherService(), server)
server.add_insecure_port('[::]:50051')
server.start()
server.wait_for_termination()
```

### 4. Implement Client
```python
import grpc
import weather_pb2
import weather_pb2_grpc

with grpc.insecure_channel('localhost:50051') as channel:
    stub = weather_pb2_grpc.WeatherProviderStub(channel)
    request = weather_pb2.WeatherRequest(city="London")
    response = stub.GetWeather(request)
    print(response.temperature)
```

## 🔑 Key Concepts

| Concept | Meaning |
|---------|---------|
| **RPC** | Remote Procedure Call - calling functions on remote servers |
| **Proto File** | Text file defining messages and services (language-independent) |
| **Message** | Data structure with typed fields (like classes/structs) |
| **Service** | Collection of RPC methods (like an interface) |
| **Stub** | Client-side proxy for calling remote methods |
| **Servicer** | Server-side base class for implementing RPC methods |
| **Channel** | Connection between client and server |
| **Serialization** | Converting objects to binary format (Protocol Buffers) |
| **gRPC** | Framework using HTTP/2 + Protocol Buffers for efficient RPC |

## 🏗️ Architecture

```
Client                          Server
  └─ Channel ──────────────────> [::]:50051
      └─ Stub                        └─ WeatherProviderServicer
          └─ GetWeather(req)             └─ GetWeather() impl
              └─ Request (binary)            └─ Response (binary)
```

## 📊 gRPC vs REST

| Aspect | REST | gRPC |
|--------|------|------|
| Protocol | HTTP/1.1 | HTTP/2 |
| Format | JSON/XML (text) | Protocol Buffers (binary) |
| Payload Size | Larger | Smaller (~70% reduction) |
| Speed | Slower | Faster |
| Type Safety | Manual, documentation-based | Automatic, proto-defined |
| Streaming | Complex | Native, bidirectional |
| Learning Curve | Simple | Steeper |
| Browser Support | Yes | Limited (gRPC-web needed) |

## 🚀 Use Cases

- **Microservices** - Efficient service-to-service communication
- **Real-time Applications** - Streaming responses
- **High-frequency APIs** - Bandwidth and latency critical
- **Strongly Typed Systems** - When type safety matters
- **Internal APIs** - Between services in same network

## 📦 Installation

```bash
pip install grpcio grpcio-tools
```

## 🔗 Related Files

- `weather.proto` - Service definition
- `weather_pb2.py` - Generated message classes
- `weather_pb2_grpc.py` - Generated service classes
- `server.py` - gRPC server implementation
- `client.py` - gRPC client (wrapped in FastAPI REST)

## 📖 Learning Path

1. Start with **[01-grpc-basics.md](01-grpc-basics.md)** - Understand what gRPC is
2. Read **[02-protocol-buffers.md](02-protocol-buffers.md)** - Learn proto syntax
3. Study **[03-code-generation.md](03-code-generation.md)** - How to generate code
4. Implement **[04-server-implementation.md](04-server-implementation.md)** - Build server
5. Implement **[05-client-implementation.md](05-client-implementation.md)** - Build client
6. Trace **[06-communication-flow.md](06-communication-flow.md)** - Understand interaction
7. Review **[07-weather-app-example.md](07-weather-app-example.md)** - See complete example

## 💡 Tips

- Always regenerate code after modifying `.proto` file
- Use field numbers 1-15 for frequently used fields (more efficient)
- Handle errors properly with gRPC status codes
- Use timeouts in client calls
- Test with multiple concurrent clients
- Monitor server logs for debugging

## 🎓 Next Topics

- Bidirectional Streaming
- Server Streaming
- TLS/SSL Security
- Interceptors for logging/auth
- Load balancing
- gRPC-web for browser clients
- Deployment (Docker, Kubernetes)

---

**Created:** March 3, 2026  
**Project:** grpc-weather-app  
**Status:** Educational Reference
