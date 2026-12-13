from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from blog.views import RegistrationView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('pages/', include('pages.urls', namespace='pages')),
    # Стандартные auth-маршруты
    # (login, logout, password_change, password_reset…)
    path('auth/', include('django.contrib.auth.urls')),
    # Регистрация (имя `registration` без namespace, как в header.html)
    path('auth/registration/',
         RegistrationView.as_view(), name='registration'),
    path('', include('blog.urls', namespace='blog')),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL, document_root=settings.MEDIA_ROOT
    )

handler403 = 'pages.views.handler403'
handler404 = 'pages.views.handler404'
handler500 = 'pages.views.handler500'
