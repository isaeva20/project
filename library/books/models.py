from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class Author(models.Model):
    """Модель автора"""
    first_name = models.CharField(max_length=100, verbose_name="First Name")
    last_name = models.CharField(max_length=100, verbose_name="Last Name")
    birth_date = models.DateField(verbose_name="Birth Date", null=True, blank=True)
    country = models.CharField(max_length=100, verbose_name="Country", default="Unknown")
    
    class Meta:
        ordering = ['last_name', 'first_name']
        verbose_name = "Author"
        verbose_name_plural = "Authors"
    
    def __str__(self):
        return f"{self.first_name} {self.last_name}"

class Book(models.Model):
    """Модель книги"""
    GENRE_CHOICES = [
        ('FIC', 'Fiction'),
        ('NF', 'Non-Fiction'),
        ('SCI', 'Science'),
        ('BIO', 'Biography'),
        ('HIS', 'History'),
        ('FAN', 'Fantasy'),
        ('ROM', 'Romance'),
        ('THR', 'Thriller'),
    ]
    
    title = models.CharField(max_length=200, verbose_name="Title")
    author = models.ForeignKey(
        Author, 
        on_delete=models.CASCADE, 
        related_name='books',
        verbose_name="Author"
    )
    genre = models.CharField(
        max_length=3, 
        choices=GENRE_CHOICES, 
        default='FIC',
        verbose_name="Genre"
    )
    published_year = models.PositiveIntegerField(
        verbose_name="Published Year",
        validators=[
            MinValueValidator(1000),
            MaxValueValidator(2100)
        ]
    )
    pages = models.PositiveIntegerField(
        verbose_name="Number of Pages",
        null=True,
        blank=True
    )
    is_available = models.BooleanField(default=True, verbose_name="Is Available")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created At")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Updated At")
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Book"
        verbose_name_plural = "Books"
    
    def __str__(self):
        return f"{self.title} ({self.published_year})"
