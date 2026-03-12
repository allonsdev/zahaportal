from django.contrib import admin
# admin.py
from django.contrib import admin
from .models import *


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'start_date', 'end_date')
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ('title', 'category')
    list_filter = ('status',)


@admin.register(File)
class FileAdmin(admin.ModelAdmin):
    list_display = ('file', 'uploaded_at', 'description')
    search_fields = ('description',)


@admin.register(UserFileLink)
class UserFileLinkAdmin(admin.ModelAdmin):
    list_display = ('user', 'file', 'label', 'access_level', 'linked_at')
    list_filter = ('access_level', 'linked_at')
    search_fields = ('user__username', 'label')


@admin.register(Publication)
class PublicationAdmin(admin.ModelAdmin):
    list_display = ('title', 'published_date', 'journal_name', 'doi')
    list_filter = ('published_date',)
    search_fields = ('title', 'authors', 'journal_name')


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'start_datetime', 'end_datetime', 'location', 'all_day', 'is_recurring')
    list_filter = ('start_datetime', 'all_day', 'is_recurring')
    search_fields = ('title', 'location')


class BlogAttachmentInline(admin.TabularInline):
    model = BlogAttachment
    extra = 1


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'published_date')
    list_filter = ('published_date',)
    search_fields = ('title', 'author')
    inlines = [BlogAttachmentInline]
    
    
@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ('title',)
    
    
@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ('name', 'role', 'email')
    search_fields = ('name', 'role')


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ('name', 'role')


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ('name', 'country', 'director_name', 'website')
    search_fields = ('name', 'country', 'director_name')
    list_filter = ('country',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'submitted_at')
    search_fields = ('name', 'email', 'subject')


@admin.register(SiteVisit)
class SiteVisitAdmin(admin.ModelAdmin):
    list_display = ('ip_address', 'path', 'visited_at')
    readonly_fields = ('ip_address', 'path', 'user_agent', 'visited_at')
    ordering = ('-visited_at',)


@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'uploaded_at')
    search_fields = ('title',)
    ordering = ('-uploaded_at',)
    
    
    
@admin.register(MemberOrganisation)
class MemberOrganisationAdmin(admin.ModelAdmin):
    list_display = ('name', 'country_director', 'email', 'contact_number')
    list_filter = ('country_director',)
    search_fields = ('name', 'country_director', 'email')
    prepopulated_fields = {'slug': ('name',)}
    
from django.contrib import admin
from .models import (
    Commodity,
    Market,
    Currency,
    Enumerator,
    PriceEntry,
    LivestockPrice,
    PaymentMethod,
    PurchaseRestriction,
)

@admin.register(Commodity)
class CommodityAdmin(admin.ModelAdmin):
    list_display = ('name', 'unit')
    search_fields = ('name',)

@admin.register(Market)
class MarketAdmin(admin.ModelAdmin):
    list_display = ('name', 'district', 'province', 'classification')
    search_fields = ('name', 'district', 'province')
    list_filter = ('province', 'district')

@admin.register(Currency)
class CurrencyAdmin(admin.ModelAdmin):
    list_display = ('code', 'name')
    search_fields = ('code', 'name')

@admin.register(Enumerator)
class EnumeratorAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(PriceEntry)
class PriceEntryAdmin(admin.ModelAdmin):
    list_display = ('commodity', 'market', 'enumerator', 'date_of_interview', 'available', 'price_usd', 'price_zig')
    list_filter = ('date_of_interview', 'market', 'commodity')
    search_fields = ('commodity__name', 'market__name')

@admin.register(LivestockPrice)
class LivestockPriceAdmin(admin.ModelAdmin):
    list_display = ('animal_type', 'market', 'enumerator', 'date_of_interview', 'price_usd', 'price_zig')
    list_filter = ('animal_type', 'date_of_interview')
    search_fields = ('market__name',)

@admin.register(PaymentMethod)
class PaymentMethodAdmin(admin.ModelAdmin):
    list_display = ('method', 'market', 'date_of_interview')
    list_filter = ('method', 'market')

@admin.register(PurchaseRestriction)
class PurchaseRestrictionAdmin(admin.ModelAdmin):
    list_display = ('commodity', 'market', 'date_of_interview', 'restriction_type')
    list_filter = ('restriction_type', 'commodity', 'market')
