class RequestLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        print(f"=== MIDDLEWARE DEBUG ===")
        print(f"Method: {request.method}")
        print(f"Path: {request.path}")
        print(f"Content-Type: {request.content_type}")
        print(f"Headers: {dict(request.headers)}")
        print(f"Body: {request.body}")
        print(f"POST data: {request.POST}")
        print(f"GET data: {request.GET}")
        try:
            print(f"JSON data: {request.data}")
        except Exception as e:
            print(f"JSON data error: {e}")
        print(f"=====================")
        
        response = self.get_response(request)
        
        print(f"Response status: {response.status_code}")
        print(f"Response data: {getattr(response, 'data', 'No data')}")
        print(f"=== END MIDDLEWARE DEBUG ===")
        
        return response
