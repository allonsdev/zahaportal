from .models import SiteVisit
from django.utils.deprecation import MiddlewareMixin


class LogVisitorMiddleware(MiddlewareMixin):
    def process_request(self, request):
        try:
            ip = request.META.get('REMOTE_ADDR')
            user_agent = request.META.get('HTTP_USER_AGENT', '')[:255]
            path = request.path

            SiteVisit.objects.create(
                ip_address=ip,
                path=path,
                user_agent=user_agent
            )
        except Exception as e:
            # Optional: log the error if needed
            pass
