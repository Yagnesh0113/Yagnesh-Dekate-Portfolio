from django.db import models

class Profile(models.Model):
    full_name = models.CharField(max_length=120, default="Yagnesh Dekate")
    headline = models.CharField(max_length=220, default="Python & Django Developer | Django REST Framework | AWS & DevOps")
    summary = models.TextField(blank=True)
    location = models.CharField(max_length=160, default="Nagpur, Maharashtra, India")
    email = models.EmailField(default="yagneshd1301@gmail.com")
    phone = models.CharField(max_length=30, default="+91 9767862278")
    linkedin_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)
    website_url = models.URLField(blank=True)
    available_for_work = models.BooleanField(default=True)

    def __str__(self):
        return self.full_name

class Skill(models.Model):
    CATEGORY_CHOICES = [
        ("Backend", "Backend"), ("Frontend", "Frontend"), ("Database", "Database"),
        ("Cloud & DevOps", "Cloud & DevOps"), ("Tools", "Tools"), ("Security", "Security"),
    ]
    name = models.CharField(max_length=80)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default="Backend")
    proficiency = models.PositiveSmallIntegerField(default=75, help_text="0 to 100")
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name

class Project(models.Model):
    title = models.CharField(max_length=160)
    slug = models.SlugField(unique=True)
    short_description = models.CharField(max_length=260)
    description = models.TextField(blank=True)
    technologies = models.CharField(max_length=400, help_text="Comma-separated technologies")
    project_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)
    image_url = models.URLField(blank=True)
    is_featured = models.BooleanField(default=False)
    show_on_resume = models.BooleanField(default=True)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-is_featured", "-updated_at"]

    def __str__(self):
        return self.title

class Experience(models.Model):
    role = models.CharField(max_length=140)
    company = models.CharField(max_length=140)
    location = models.CharField(max_length=120, blank=True)
    start_date = models.CharField(max_length=40)
    end_date = models.CharField(max_length=40)
    description = models.TextField()
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order"]

    def __str__(self):
        return f"{self.role} - {self.company}"

class Education(models.Model):
    qualification = models.CharField(max_length=140)
    institution = models.CharField(max_length=160)
    period = models.CharField(max_length=80)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order"]

    def __str__(self):
        return self.qualification

class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    subject = models.CharField(max_length=180, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} - {self.subject or 'Contact'}"
