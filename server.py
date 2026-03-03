import grpc
from concurrent import futures
import weather_pb2
import weather_pb2_grpc

# This class implements the 'WeatherProvider' we defined in our .proto
class WeatherService(weather_pb2_grpc.WeatherProviderServicer):
    
    def GetWeather(self, request, context):
        # 'request' has the 'city' string we defined
        print(f"Received request for city: {request.city}")
        
        # We return a 'WeatherResponse' object
        return weather_pb2.WeatherResponse(
            temperature=25.5,
            conditions="Cloudy"
        )


def serve():
    """Start the gRPC server and wait for termination.

    This is the standard server entry point used in gRPC Python examples.
    """

    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    weather_pb2_grpc.add_WeatherProviderServicer_to_server(WeatherService(), server)
    server.add_insecure_port('[::]:50051')  # standard gRPC port
    print("gRPC Server started on port 50051...")
    server.start()

    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        print("Shutting down gRPC server...")
        server.stop(0)


if __name__ == '__main__':
    serve()
