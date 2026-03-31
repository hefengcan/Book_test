from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.views.static import serve

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('library.urls')),
    # 提供前端文件的静态文件服务
    re_path(r'^(?P<path>.*)$', serve, {
        'document_root': settings.STATICFILES_DIRS[0],
        'show_indexes': True,
    }),
]
