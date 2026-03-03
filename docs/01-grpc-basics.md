# gRPC Basics - Learning Notes

## What is gRPC?

**gRPC** stands for **"gRPC Remote Procedure Call"** and is a modern, high-performance framework for building distributed systems and microservices.

### Key Characteristics

1. **Open Source Framework** - Developed and maintained by Google
2. **Language Agnostic** - Works with multiple programming languages (Python, Go, Java, C++, etc.)
3. **Based on HTTP/2** - Uses HTTP/2 protocol for efficient communication
4. **Protocol Buffers** - Uses Protocol Buffers (protobuf) for data serialization by default

## Why Use gRPC?

| Aspect | Traditional REST | gRPC |
|--------|------------------|------|
| **Serialization** | JSON (text-based, larger) | Protocol Buffers (binary, compact) |
| **Protocol** | HTTP/1.1 (one request-response per connection) | HTTP/2 (multiplexing, streaming) |
| **Performance** | Slower, larger payloads | Faster, smaller payloads |
| **Type Safety** | Rely on documentation/API contracts | Strongly typed via .proto files |
| **Bidirectional Streaming** | Not native | Native support |

## Core Concepts

### 1. **RPC (Remote Procedure Call)**
- Abstraction that allows you to call functions on remote servers as if they were local
- The complexity of networking is hidden from the developer

### 2. **Service Definition**
- Defined in `.proto` files
- Specifies what operations/functions are available
- Specifies what data flows in (request) and out (response)

### 3. **Messages (Data Structures)**
- Defined in `.proto` files
- Similar to structs or classes
- Contain typed fields with field numbers

### 4. **Stubs**
- Client-side representation of the remote service
- Generated from `.proto` files
- Used to make calls to the remote service

### 5. **Servicer**
- Server-side implementation of the service
- A class that implements the RPC methods
- Handles incoming requests and returns responses

## gRPC Communication Flow

```
Client                          Server
  |                               |
  |--- Creates Connection ------> |
  |                               |
  |--- Sends WeatherRequest ----> | (Serialized as binary)
  |                               |
  |                      Processes Request
  |                      (GetWeather method)
  |                               |
  |<-- Returns WeatherResponse --- |
  |    (Serialized as binary)      |
  |                               |
```

## gRPC vs Other Approaches

### REST API
```
GET /api/weather/London
Returns: JSON with weather data
```

### gRPC Service
```
WeatherRequest(city="London")
Returns: WeatherResponse object (binary formatted)
```

## Installation

For Python:
```bash
pip install grpcio grpcio-tools
```

- `grpcio`: The gRPC framework
- `grpcio-tools`: Command-line tools to compile `.proto` files

## Next Steps

1. Learn about **Protocol Buffers** syntax and how to define `.proto` files
2. Understand how to **generate code** from Proto files
3. Implement a **gRPC Server** that handles requests
4. Build a **gRPC Client** to make requests
