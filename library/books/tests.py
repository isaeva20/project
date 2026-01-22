from django.test import TestCase, Client
from django.urls import reverse

class IntegrationTests(TestCase):
    def setUp(self):
        self.client = Client()
    
    def test_health_endpoint(self):
        """Тест health endpoint"""
        response = self.client.get('/health/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['status'], 'healthy')
    
    def test_empty_endpoint_200(self):
        """Тест пустого endpoint с проверкой 200 статуса"""
        response = self.client.get('/test/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('message', response.json())
    
    def test_correlation_id_present(self):
        """Тест наличия Correlation-ID в заголовках"""
        correlation_id = 'test-correlation-id-123'
        response = self.client.get('/test/', HTTP_X_CORRELATION_ID=correlation_id)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get('X-Correlation-ID'), correlation_id)
    
    def test_correlation_id_generated(self):
        """Тест генерации Correlation-ID если не передан"""
        response = self.client.get('/test/')
        self.assertEqual(response.status_code, 200)
        self.assertIsNotNone(response.get('X-Correlation-ID'))
        self.assertGreater(len(response.get('X-Correlation-ID', '')), 0)