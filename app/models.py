# models.py
from django.db import models
from django.utils import timezone
from django.db import models
from django.utils.text import slugify
from django.utils import timezone
from django.contrib.auth.models import User

from django.db import models
from django.utils.text import slugify

class MemberOrganisation(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True)
    country_director = models.CharField(max_length=255)
    logo = models.ImageField(upload_to='member_logos/', blank=True, null=True)
    description = models.TextField()
    email = models.EmailField()
    address = models.TextField()
    contact_number = models.CharField(max_length=20)
    director_profile = models.ImageField(upload_to='director_profiles/', blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super(MemberOrganisation, self).save(*args, **kwargs)

    def __str__(self):
        return self.name


class Project(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    short_description = models.CharField(max_length=255)
    description = models.TextField()
    category = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=[
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
        ('upcoming', 'Upcoming')
    ])
    image = models.ImageField(upload_to='projects/')
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    location = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title



class File(models.Model):
    file = models.FileField(upload_to='files/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    description = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return self.file.name


class UserFileLink(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    file = models.ForeignKey('File', on_delete=models.CASCADE ,blank=True, null=True)
    label = models.CharField(max_length=255)
    access_level = models.CharField(max_length=50, choices=[
        ('public', 'Public'),
        ('private', 'Private'),
        ('restricted', 'Restricted')
    ])
    url = models.URLField(blank=True, null=True)  # 👈 added URL field
    linked_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.label}"


class Publication(models.Model):
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True)
    abstract = models.TextField()
    authors = models.TextField(help_text="Separate multiple authors with commas")
    published_date = models.DateField()
    journal_name = models.CharField(max_length=255, blank=True)
    doi = models.CharField(max_length=100, blank=True, null=True)
    cover_image = models.ImageField(upload_to='publications/covers/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    file = models.FileField(upload_to='publications/files/', null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.published_date})"


class Event(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField()
    location = models.CharField(max_length=255)
    banner = models.ImageField(upload_to='events/', null=True, blank=True)
    all_day = models.BooleanField(default=False)
    is_recurring = models.BooleanField(default=False)
    recurrence_rule = models.TextField(blank=True, help_text="RFC 5545 recurrence rule string, if applicable")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} - {self.start_datetime.strftime('%Y-%m-%d %H:%M')}"

    def to_calendar_event(self):
        return {
            "id": self.id,
            "title": self.title,
            "start": self.start_datetime.isoformat(),
            "end": self.end_datetime.isoformat(),
            "allDay": self.all_day
        }


class BlogPost(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    content = models.TextField()
    cover_image = models.ImageField(upload_to='blog/covers/', null=True, blank=True)
    author = models.CharField(max_length=100)
    published_date = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class BlogAttachment(models.Model):
    blog_post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to='blog/attachments/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.blog_post.title} - {self.file.name}"


class TeamMember(models.Model):
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=100)
    bio = models.TextField()
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    photo = models.ImageField(upload_to='team/')
    facebook = models.URLField(blank=True)
    twitter = models.URLField(blank=True)
    linkedin = models.URLField(blank=True)

    def __str__(self):
        return self.name
    
    
    
    
class Activity(models.Model):
    title = models.CharField(max_length=200)
    subtitle = models.TextField(help_text="Short summary or intro paragraph")
    description = models.TextField(help_text="Full detailed description")
    key_activities = models.TextField(help_text="List key activities separated by line breaks")

    def get_activities_list(self):
        return self.key_activities.strip().split('\n')

    def __str__(self):
        return self.title


class Testimonial(models.Model):
    name = models.CharField(max_length=100)
    message = models.TextField()
    role = models.CharField(max_length=100, blank=True)
    photo = models.ImageField(upload_to='testimonials/', blank=True, null=True)

    def __str__(self):
        return f"{self.name} - {self.role}"

class Partner(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    logo = models.ImageField(upload_to='partners/logos/')
    website = models.URLField(blank=True)
    description = models.TextField(blank=True, help_text="Provide a detailed description of the partner.")
    country = models.CharField(max_length=100, blank=True)
    director_name = models.CharField(max_length=150, blank=True, help_text="Name of the country or regional director")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


    def __str__(self):
        return self.name

class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.subject} from {self.name}"


class SiteVisit(models.Model):
    ip_address = models.GenericIPAddressField()
    path = models.CharField(max_length=500)
    user_agent = models.TextField()
    visited_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.ip_address} - {self.path}"



class GalleryImage(models.Model):
    title = models.CharField(max_length=255, blank=True)  # optional title
    image = models.ImageField(upload_to='gallery_images/')  # image file upload location
    uploaded_at = models.DateTimeField(auto_now_add=True)  # timestamp

    def __str__(self):
        return self.title or f"Image {self.id}"
    


class Commodity(models.Model):
    name = models.CharField(max_length=100)
    unit = models.CharField(max_length=100, blank=True)  # Made optional

    def __str__(self):
        return f"{self.name} - {self.unit}" if self.unit else self.name

class Market(models.Model):
    name = models.CharField(max_length=255)
    classification = models.CharField(max_length=100, blank=True, null=True)
    district = models.CharField(max_length=100)
    province = models.CharField(max_length=100)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} ({self.district}, {self.province})"

class Currency(models.Model):
    code = models.CharField(max_length=10)
    name = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return self.code

class Enumerator(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name

class PriceEntry(models.Model):
    market = models.ForeignKey(Market, on_delete=models.CASCADE)
    commodity = models.ForeignKey(Commodity, on_delete=models.CASCADE)
    enumerator = models.ForeignKey(Enumerator, on_delete=models.SET_NULL, null=True)
    date_of_interview = models.DateField()
    available = models.BooleanField()
    price_usd = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    price_zig = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    def __str__(self):
        return f"{self.commodity.name} in {self.market.name} on {self.date_of_interview}"

class LivestockPrice(models.Model):
    LIVESTOCK_TYPES = [
        ('cattle', 'Cattle'),
        ('goat', 'Goat'),
        ('chicken', 'Chicken'),
    ]
    market = models.ForeignKey(Market, on_delete=models.CASCADE)
    enumerator = models.ForeignKey(Enumerator, on_delete=models.SET_NULL, null=True)
    date_of_interview = models.DateField()
    animal_type = models.CharField(max_length=20, choices=LIVESTOCK_TYPES)
    price_usd = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    price_zig = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    def __str__(self):
        return f"{self.animal_type} in {self.market.name} on {self.date_of_interview}"

class PaymentMethod(models.Model):
    market = models.ForeignKey(Market, on_delete=models.CASCADE)
    date_of_interview = models.DateField()
    method = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.method} - {self.market.name}"

class PurchaseRestriction(models.Model):
    market = models.ForeignKey(Market, on_delete=models.CASCADE)
    commodity = models.ForeignKey(Commodity, on_delete=models.CASCADE)
    date_of_interview = models.DateField()
    restriction_type = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.commodity} - {self.restriction_type}"
