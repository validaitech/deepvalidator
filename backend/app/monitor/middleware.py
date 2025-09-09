import time
from typing import Callable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from prometheus_client import Counter, Histogram, Gauge

from app.core.logging import get_logger

logger = get_logger(__name__)

# Prometheus metrics
REQUEST_COUNT = Counter(
    'deepvalidator_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status_code']
)

REQUEST_DURATION = Histogram(
    'deepvalidator_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint']
)

ACTIVE_REQUESTS = Gauge(
    'deepvalidator_active_requests',
    'Number of active HTTP requests'
)

REQUEST_SIZE = Histogram(
    'deepvalidator_request_size_bytes',
    'HTTP request size in bytes',
    ['method', 'endpoint']
)

RESPONSE_SIZE = Histogram(
    'deepvalidator_response_size_bytes',
    'HTTP response size in bytes',
    ['method', 'endpoint']
)

class PrometheusMiddleware(BaseHTTPMiddleware):
    """Middleware to collect Prometheus metrics for FastAPI requests"""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Extract endpoint info
        method = request.method
        path = request.url.path
        
        # Normalize path to remove IDs (for better grouping)
        normalized_path = self._normalize_path(path)
        
        # Track request size
        content_length = request.headers.get('content-length')
        if content_length:
            try:
                REQUEST_SIZE.labels(method=method, endpoint=normalized_path).observe(int(content_length))
            except ValueError:
                pass
        
        # Start timing
        start_time = time.time()
        ACTIVE_REQUESTS.inc()
        
        try:
            # Process request
            response = await call_next(request)
            
            # Calculate metrics
            duration = time.time() - start_time
            status_code = response.status_code
            
            # Record metrics
            REQUEST_COUNT.labels(
                method=method, 
                endpoint=normalized_path, 
                status_code=status_code
            ).inc()
            
            REQUEST_DURATION.labels(
                method=method, 
                endpoint=normalized_path
            ).observe(duration)
            
            # Track response size if available
            if hasattr(response, 'headers') and 'content-length' in response.headers:
                try:
                    response_size = int(response.headers['content-length'])
                    RESPONSE_SIZE.labels(method=method, endpoint=normalized_path).observe(response_size)
                except ValueError:
                    pass
            
            return response
            
        except Exception as e:
            # Record error metrics
            duration = time.time() - start_time
            REQUEST_COUNT.labels(
                method=method, 
                endpoint=normalized_path, 
                status_code=500
            ).inc()
            
            REQUEST_DURATION.labels(
                method=method, 
                endpoint=normalized_path
            ).observe(duration)
            
            logger.error(f"Request failed: {method} {path} - {str(e)}")
            raise
            
        finally:
            ACTIVE_REQUESTS.dec()
    
    def _normalize_path(self, path: str) -> str:
        """Normalize URL path by replacing IDs with placeholders"""
        import re
        
        # Replace numeric IDs
        path = re.sub(r'/\d+', '/{id}', path)
        
        # Replace UUIDs
        path = re.sub(
            r'/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}',
            '/{uuid}',
            path
        )
        
        # Replace other common ID patterns
        path = re.sub(r'/[a-zA-Z0-9_-]{16,}', '/{id}', path)
        
        return path
