import time
from collections.abc import Callable
from functools import wraps
from typing import Any

from django.db import connection

from .metrics import latency_histogram


def measure_db_latency(func: Callable) -> Callable:
    """
    Декоратор для измерения задержки интеграционных запросов к БД
    """
    @wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            return result
        finally:
            latency = time.time() - start_time
            # Получаем информацию о выполненных запросах
            queries = connection.queries if hasattr(connection, 'queries') else []
            query_count = len(queries)

            # Записываем метрики
            latency_histogram.labels(
                method='DB',
                endpoint=func.__name__,
                status='success' if 'result' in locals() else 'error'
            ).observe(latency)

            # Логирование (будет использован correlation_id из middleware)
            import logging
            logger = logging.getLogger(__name__)
            logger.info(f"Database operation {func.__name__} took {latency:.3f}s with {query_count} queries")

    return wrapper
