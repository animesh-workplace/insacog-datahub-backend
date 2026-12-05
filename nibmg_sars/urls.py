"""nibmg_sars URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
	https://docs.djangoproject.com/en/2.2/topics/http/urls/
Examples:
Function views
	1. Add an import:  from my_app import views
	2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
	1. Add an import:  from other_app.views import Home
	2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
	1. Import the include() function: from django.urls import include, path
	2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
import os
import redis
from dotenv import load_dotenv
from django.contrib import admin
from django.conf import settings
from django.db import connection
from django.http import JsonResponse
from django.urls import path, include
from django.conf.urls.static import static
from rest_framework.documentation import include_docs_urls
from nibmg_sars.celery import app as celery_app

admin.site.site_title  	=  'INSACOG DataHub'
admin.site.site_header  =  '[ INSACOG DataHub ]'
admin.site.index_title 	=  'Admin Panel'

load_dotenv(os.path.join(settings.BASE_DIR, '.env'))


def health_check(request):
	try:
		with connection.cursor() as cursor:
			cursor.execute('SELECT 1')
		return JsonResponse({
			'status': 'ok',
			'portal': 'insacog-datahub',
			'database': 'ok',
		})
	except Exception:
		return JsonResponse({
			'status': 'error',
			'portal': 'insacog-datahub',
			'database': 'error',
		}, status=503)


def health_redis(request):
	try:
		client = redis.Redis(
			host=os.getenv('CELERY_BROKER_NAME', 'redis'),
			port=int(os.getenv('CELERY_BROKER_PORT', '6379')),
			socket_connect_timeout=2,
			socket_timeout=2,
		)
		if client.ping():
			return JsonResponse({
				'status': 'ok',
				'portal': 'insacog-datahub',
				'service': 'message-broker',
			})
	except Exception:
		pass
	return JsonResponse({
		'status': 'error',
		'portal': 'insacog-datahub',
		'service': 'message-broker',
	}, status=503)


def health_celery(request):
	try:
		response = celery_app.control.inspect(timeout=2.0).ping()
		if response:
			return JsonResponse({
				'status': 'ok',
				'portal': 'insacog-datahub',
				'service': 'task-queue',
				'workers': len(response),
			})
	except Exception:
		pass
	return JsonResponse({
		'status': 'error',
		'portal': 'insacog-datahub',
		'service': 'task-queue',
		'workers': 0,
	}, status=503)


urlpatterns = [
	path(settings.BASE_URL, include([
		path('health', health_check, name='health'),
		path('admin/', admin.site.urls),
		path('api/health/', health_check, name='api-health'),
		path('api/health', health_check, name='api-health-noslash'),
		path('api/health/redis/', health_redis, name='api-health-redis'),
		path('api/health/redis', health_redis, name='api-health-redis-noslash'),
		path('api/health/celery/', health_celery, name='api-health-celery'),
		path('api/health/celery', health_celery, name='api-health-celery-noslash'),
		path('api/auth/', include(('accounts.api.urls', 'accounts'), namespace='api-auth')),
		path('api/files/', include(('sequences.api.urls', 'sequences'), namespace='api-upload')),
		path('api/', include_docs_urls(title='API Documentation')),
	])),
]

if settings.DEBUG :
	urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
