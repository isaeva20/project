from rest_framework import serializers
from .models import Author, Book

class AuthorSerializer(serializers.ModelSerializer):
    """Сериализатор для автора"""
    full_name = serializers.SerializerMethodField()
    books_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Author
        fields = ['id', 'first_name', 'last_name', 'full_name', 'birth_date', 
                 'country', 'books_count']
    
    def get_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"
    
    def get_books_count(self, obj):
        return obj.books.count()

class BookSerializer(serializers.ModelSerializer):
    """Сериализатор для книги"""
    author_name = serializers.CharField(source='author.full_name', read_only=True)
    author_details = AuthorSerializer(source='author', read_only=True)
    
    class Meta:
        model = Book
        fields = ['id', 'title', 'author', 'author_name', 'author_details', 
                 'genre', 'published_year', 'pages', 'is_available', 
                 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']
    
    def validate_published_year(self, value):
        """Проверка года публикации"""
        if value < 1000 or value > 2100:
            raise serializers.ValidationError(
                "Published year must be between 1000 and 2100"
            )
        return value
    
    def validate(self, data):
        """Проверка количества страниц"""
        pages = data.get('pages')
        if pages and pages < 1:
            raise serializers.ValidationError(
                {"pages": "Number of pages must be positive"}
            )
        return data