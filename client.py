from fastapi import FastAPI
import grpc
import weather_pb2
import weather_pb2_grpc

app = FastAPI()

@app.get("/weather/{city}")
def get_weather_report(city: str):
    # 1. Open a 'channel' (a connection) to the gRPC server
    with grpc.insecure_channel('localhost:50051') as channel:
        # 2. Create a 'stub' (the client-side representative of the service)
        stub = weather_pb2_grpc.WeatherProviderStub(channel)
        
        # 3. Create the Request object
        request = weather_pb2.WeatherRequest(city=city)
        
        # 4. Make the actual call
        response = stub.GetWeather(request)
        
    # FastAPI automatically converts this dictionary to JSON
    return {
        "city": city,
        "temperature": response.temperature,
        "conditions": response.conditions
    }