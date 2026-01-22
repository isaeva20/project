import uuid
import time
import logging
from django.http import HttpRequest, HttpResponse
from django.utils.deprecation import MiddlewareMixin
from django.utils.module_loading import import_string
from django.conf import settings
from .metrics import request_counter, latency_histogram

logger = logging.getLogger(__name__)

class CorrelationIDMiddleware(MiddlewareMixin):
    def process_request(self, request: HttpRequest) -> None:
        correlation_id = request.headers.get('X-Correlation-ID')
        if not correlation_id:
            correlation_id = str(uuid.uuid4())
        
        request.correlation_id = correlation_id

    def process_response(self, request: HttpRequest, response: HttpResponse) -> HttpResponse:
        correlation_id = getattr(request, 'correlation_id', None)
        if correlation_id:
            response['X-Correlation-ID'] = correlation_id
        return response

class RequestCounterMiddleware(MiddlewareMixin):
    def process_response(self, request: HttpRequest, response: HttpResponse) -> HttpResponse:
        request_counter.labels(
            method=request.method,
            endpoint=request.path,
            status=response.status_code
        ).inc()
        
        # Обновляем счетчики по статусам
        status_code = response.status_code
        if 200 <= status_code < 300:
            request_counter.labels(method='ALL', endpoint='ALL', status='2xx').inc()
        elif 400 <= status_code < 500:
            request_counter.labels(method='ALL', endpoint='ALL', status='4xx').inc()
        elif 500 <= status_code < 600:
            request_counter.labels(method='ALL', endpoint='ALL', status='5xx').inc()
        
        return response

class LatencyMiddleware(MiddlewareMixin):
    def process_request(self, request: HttpRequest) -> None:
        request.start_time = time.time()

    def process_response(self, request: HttpRequest, response: HttpResponse) -> HttpResponse:
        if hasattr(request, 'start_time'):
            latency = time.time() - request.start_time
            latency_histogram.labels(
                method=request.method,
                endpoint=request.path,
                status=response.status_code
            ).observe(latency)
            
            correlation_id = getattr(request, 'correlation_id', 'unknown')
            logger.info(f"Request {request.method} {request.path} completed in {latency:.3f}s with status {response.status_code}")
        
        return response

class CorrelationIDFilter(logging.Filter):
    def filter(self, record):
        
        try:
            # Попытка получить correlation_id из текущего запроса
            
            request = None
            for stack in reversed(import_string(settings.MIDDLEWARE[0])):
                if hasattr(stack, 'request'):
                    request = stack.request
                    break
            
            if request and hasattr(request, 'correlation_id'):
                record.correlation_id = request.correlation_id
            else:
                record.correlation_id = 'system'
        except:
            record.correlation_id = 'system'
        
        return True