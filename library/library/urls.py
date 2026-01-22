from django.contrib import admin
from django.urls import include, path

from books.views import DatabaseTestView, HealthCheckView, MetricsView, TestView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('books.urls')),
    path('health/', HealthCheckView.as_view(), name='health'),
    path('test/', TestView.as_view(), name='test'),
    path('metrics/', MetricsView.as_view(), name='metrics'),
    path('db-test/', DatabaseTestView.as_view(), name='db_test'),
]
