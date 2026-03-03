# Protocol Buffers (Protobuf) - Learning Notes

## What are Protocol Buffers?

**Protocol Buffers** is a method of serializing structured data developed by Google. It's:
- **Language-independent** - Can be used with Python, Java, Go, C++, etc.
- **Platform-independent** - Works on any OS
- **Extensible** - New fields can be added without breaking existing code
- **More efficient** than JSON or XML - Smaller file size, faster parsing

## .proto File Format

A `.proto` file is a text file that defines the structure of your data and services.

### Basic Syntax

```protobuf
syntax = "proto3";          // Protocol Buffers version (3 is current standard)

package weather;             // Package/namespace for the code

message WeatherRequest {
  string city = 1;           // Field: type, name, field number
}

message WeatherResponse {
  float temperature = 1;
  string conditions = 2;
}

service WeatherProvider {
  rpc GetWeather(WeatherRequest) returns (WeatherResponse);
}
```

## Understanding Message Structure

### Message Definition
```protobuf
message WeatherResponse {
  float temperature = 1;
  string conditions = 2;
}
```

**Components:**
- `message` - Keyword to define a data structure
- `WeatherResponse` - Name of the message (like a class/struct)
- `float temperature = 1;` - Field with type `float`, name `temperature`, field number `1`
- `string conditions = 2;` - Field with type `string`, name `conditions`, field number `2`

### Field Numbers
- Numbers (1, 2, 3, etc.) identify the field in the serialized data
- **Numbers 1-15** use one byte for encoding (more efficient) - use for frequently used fields
- **Numbers 16+** use two bytes - use for less frequently used fields
- **Never reuse** field numbers (for backward compatibility)

## Common Protobuf Data Types

| Type | Meaning | Python Type |
|------|---------|-------------|
| `string` | Text | `str` |
| `int32` / `int64` | Integer | `int` |
| `float` / `double` | Decimal | `float` |
| `bool` | Boolean | `bool` |
| `bytes` | Raw bytes | `bytes` |

## Service Definition

```protobuf
service WeatherProvider {
  rpc GetWeather(WeatherRequest) returns (WeatherResponse);
}
```

**Components:**
- `service` - Keyword to define a gRPC service
- `WeatherProvider` - Name of the service (like a class with methods)
- `rpc` - Remote Procedure Call definition
- `GetWeather` - The method name
- `(WeatherRequest)` - Input message type
- `returns (WeatherResponse)` - Output message type

## Repeated Fields (Lists/Arrays)

```protobuf
message City {
  string name = 1;
  repeated string neighborhoods = 2;  // A list of strings
}
```

Generated Python code:
```python
city = pb2.City(
    name="London",
    neighborhoods=["Westminster", "Camden", "Islington"]
)
```

## Optional Fields (proto3)

```protobuf
message WeatherResponse {
  float temperature = 1;
  optional string conditions = 2;  // Can be None/not set
}
```

## Nested Messages

```protobuf
message Location {
  string city = 1;
  
  message Coordinates {
    float latitude = 1;
    float longitude = 2;
  }
  
  Coordinates coords = 2;
}
```

## Comments

```protobuf
// Single-line comment

/* Multi-line
   comment */
```

## Package/Namespace

```protobuf
package weather;  // Generated code will be in 'weather' package/module
```

In Python, this means the generated file is `weather_pb2.py` and uses the `weather` package.

## Example: Complete .proto File

```protobuf
syntax = "proto3";

package weather;

// The request message
message WeatherRequest {
  string city = 1;        // Required city name
}

// The response message
message WeatherResponse {
  float temperature = 1;  // Temperature in Celsius
  string conditions = 2;  // Weather conditions (e.g., "Cloudy")
}

// The gRPC service with RPC methods
service WeatherProvider {
  rpc GetWeather(WeatherRequest) returns (WeatherResponse);
}
```

## Proto3 vs Proto2

Proto3 is the current standard:
- Simpler syntax
- Better for interoperability
- All fields are optional by default
- No required fields
- Better performance

## Key Takeaways

1. `.proto` files are **language-independent** blueprints for your data structures and services
2. They provide a **contract** between client and server
3. Field **numbers** are immutable and used for backward compatibility
4. Messages are **auto-generated** into Python classes
5. Services are **auto-generated** into server and client code
