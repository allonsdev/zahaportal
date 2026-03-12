from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views
from app.views import MarketDataImportView
urlpatterns = [
    # Project URLs
    path('', views.index, name='index'),
    path('resourcehub', views.resourcehub, name='resourcehub'),
    path('links', views.links, name='links'),
    path('demo', views.demo, name='demo'),
    path('files', views.files, name='files'),
    path('publications', views.publications, name='publications'),
    path('calendar', views.event_list, name='calendar'),
    path('login', views.login, name='login'),
    path('dashboard', views.login, name='dashboard'),
    path('dashboards', views.dashboard, name='dashboards'),
    path('charts', views.charts, name='charts'),
    path('maps', views.maps, name='maps'),
    path('donate', views.donate, name='donate'),
    path('gallery', views.gallery, name='gallery'),
    path('contact', views.contact, name='contact'),
    path('coverage', views.coverage, name='coverage'),
    path('activity', views.activity, name='activity'),
    path('members', views.members, name='members'),
    path('import-market-data/', MarketDataImportView.as_view(), name='import_market_data'),
    path('api/dropdowns/', views.dropdown_data, name='dropdown_data'),
    path('members/<slug:slug>/', views.members_detail, name='members_detail'),
    path('logout/', views.logout_view, name='logout'),
    path('projects/', views.project_list, name='project_list'),
    path('projects/<slug:slug>/', views.project_detail, name='project_detail'),
    path("api/trend/", views.price_trend_view, name="price_trend"),
    path('api/price-trend/', views.price_trend, name='price_trend'),
    path("api/site-prices/", views.site_prices_view, name="site_prices"),
    path('api/dashboard/', views.get_dashboard_data, name='dashboard-data'),
    path('api/all-price-data/', views.all_price_data, name='all_price_data'),
    path('api/price-data/', views.price_data_api, name='price_data_api'),
    path("map/", views.map_view, name="map"),
    path("reports/", views.reports, name="reports"),
    path("api/district-availability/", views.district_availability, name="district_availability"),
    path("availability-data/", views.availability_chart_data, name="availability_chart_data"),
    path("filter-options/", views.get_filter_options, name="filter_options"),
    path('calendar/events/', views.event_json, name='calendar_events_json'),
    # Publication URLs
    path('publications/', views.publication_list, name='publication_list'),
    path('publications/<slug:slug>/', views.publication_detail, name='publication_detail'),
    path('mapx/', views.map_view, name='market_map'),
    path('market-data/', views.market_data, name='market_data'),
    path('mapsite/', views.mapn, name='market_map'),
    path('market-filtered-data/', views.filtered_market_data, name='filtered_market_data'),

    # Event URLs
    path('events/', views.events, name='events'),
    path('events/<slug:slug>/', views.event_detail, name='event_detail'),

    # Blog URLs
    path('blog/', views.blog_list, name='blog_list'),
    path('blog/<slug:slug>/', views.blog_detail, name='blog_detail'),

    # Team URLs
    path('team/', views.team_list, name='team_list'),

    # Testimonial URLs
    path('testimonials/', views.testimonial_list, name='testimonial_list'),

    # Partner URLs
    path('partners/', views.partner_list, name='partner_list'),
    path('partners/<slug:slug>/', views.partner_detail, name='partner_detail'),

    # Contact URLs
    path('contact/messages/', views.contact_messages, name='contact_messages'),

    # Site Visit URLs
    path('analytics/visits/', views.visit_logs, name='visit_logs'),
    path('api/chart-data/', views.chart_data, name='chart_data'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
