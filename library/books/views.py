from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, AllowAny
from django.http import JsonResponse
from django.views import View
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django_prometheus.exports import ExportToDjangoView
from .decorators import measure_db_latency
from .models import Author, Book
from .serializers import AuthorSerializer, BookSerializer
import logging

class AuthorViewSet(viewsets.ModelViewSet):
    """ViewSet для авторов"""
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    search_fields = ['first_name', 'last_name', 'country']
    ordering_fields = ['last_name', 'first_name', 'birth_date']
    
    @action(detail=True, methods=['get'])
    def books(self, request, pk=None):
        """Получить все книги автора"""
        author = self.get_object()
        books = author.books.all()
        serializer = BookSerializer(books, many=True)
        return Response(serializer.data)

class BookViewSet(viewsets.ModelViewSet):
    """ViewSet для книг"""
    queryset = Book.objects.select_related('author').all()
    serializer_class = BookSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filterset_fields = ['genre', 'author', 'is_available']
    search_fields = ['title', 'author__first_name', 'author__last_name']
    ordering_fields = ['title', 'published_year', 'created_at']
    
    def perform_create(self, serializer):
        """Действие при создании книги"""
        serializer.save()
    
    @action(detail=False, methods=['get'])
    def available(self, request):
        """Получить все доступные книги"""
        available_books = self.queryset.filter(is_available=True)
        serializer = self.get_serializer(available_books, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def toggle_availability(self, request, pk=None):
        """Переключить статус доступности книги"""
        book = self.get_object()
        book.is_available = not book.is_available
        book.save()
        serializer = self.get_serializer(book)
        return Response(serializer.data)
    
logger = logging.getLogger(__name__)

class HealthCheckView(View):
    @method_decorator(csrf_exempt)
    def get(self, request):
        """Endpoint для health check"""
        return JsonResponse({"status": "healthy", "service": "django_app"})

class TestView(View):
    @method_decorator(csrf_exempt)
    def get(self, request):
        """Тестовый endpoint"""
        logger.info("Test endpoint called")
        return JsonResponse({"message": "Hello from Django!"}, status=200)

class MetricsView(View):
    @method_decorator(csrf_exempt)
    def get(self, request):
        """Endpoint для метрик Prometheus"""
        return ExportToDjangoView(request)

class DatabaseTestView(View):
    @method_decorator(csrf_exempt)
    @measure_db_latency
    def get(self, request):
        """Тестовый endpoint с доступом к БД"""
        from django.db import connection
        
        @measure_db_latency
        def test_db_query():
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                return cursor.fetchone()
        
        result = test_db_query()
        logger.info(f"Database test completed with result: {result}")
        return JsonResponse({"database": "connected", "test_query": result[0] if result else None})