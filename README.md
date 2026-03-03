# grpc-weather-app

This is a simple demonstration of gRPC using Python with a Weather Provider example.  
It includes a server implementing a gRPC service and a FastAPI-based client that exposes a REST endpoint by calling the gRPC service.

## Project Structure

```
grpc-weather-app/
├── weather.proto              # Service definition
├── weather_pb2.py             # Generated message classes
├── weather_pb2_grpc.py        # Generated service/stub code
├── server.py                  # gRPC server implementation
├── client.py                  # FastAPI client wrapper
├── docs/                      # Learning notes and documentation
└── README.md                  # This file
```

## Prerequisites

- Python 3.7+ (tested with 3.12)
- `grpcio` and `grpcio-tools` packages
- `fastapi` and `uvicorn` for the REST client

Install dependencies:

```bash
pip install grpcio grpcio-tools fastapi uvicorn
```

## Generating gRPC Code

Whenever you modify `weather.proto`, regenerate the Python files:

```bash
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. weather.proto
```

## Running the Server

```bash
python server.py
```

Server listens on port `50051` for gRPC requests.

## Running the REST Client

```bash
uvicorn client:app --reload
```

The REST endpoint is available at `http://127.0.0.1:8000/weather/{city}`.

## Making a Request

```bash
curl http://localhost:8000/weather/London
```

Expected JSON response:

```json
{
  "city": "London",
  "temperature": 25.5,
  "conditions": "Cloudy"
}
```

## Documentation

Detailed learning notes are kept under the `docs/` folder; start with `docs/README.md`.

---

Created March 3, 2026.