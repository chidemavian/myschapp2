"""
URL configuration for schapp project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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

from django.conf import settings
from django.conf.urls.static import static

from django.contrib import admin

from django.urls import include, path

from schapp.views import *  

urlpatterns = [
    path('admin/', admin.site.urls),
    path('logout/', logoutuser),
    path('', index6),
    path('login/', index6),
    path('backoffice/password/reset/', passreset),
    path('welcome/', welcomecode),
    path('managers/', include('platformowners.urls')),
    path('platformadmin/', include('platformadministrators.urls')),
    path('setup/', include('setup.urls')),
    path('admissions/', include('student.urls')),
    path('controllers/', include('sysadmin.urls')),
    path('reportsheet/', include('reportsheet.urls')),
]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)