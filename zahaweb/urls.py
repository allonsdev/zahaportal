from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import i18n_patterns
from two_factor.urls import urlpatterns as tf_urls
from django.conf import settings
from django.contrib.auth import views as auth_views
from django_otp.admin import OTPAdminSite 
# ✅ Import the actual list and assign the 

from two_factor import urls as two_factor_urls
admin.site.__class__ = OTPAdminSite 
admin.site.site_header = "ZAHA Website"
admin.site.site_title = "ZAHA Website"
admin.site.index_title = "Welcome to ZAHA Website Administration"

# Language switch
urlpatterns = [
    path('i18n/', include('django.conf.urls.i18n')),
]

urlpatterns += i18n_patterns(  # ✅ No string as first tuple item
    path('admin/', admin.site.urls),
    path('', include('app.urls')),
    path('zaha/', include('cms.urls')),
)

# Static/media in dev
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
