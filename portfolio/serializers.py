from rest_framework import serializers
from .models import Profile, Skill, Project, Experience, Education, ContactMessage

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = "__all__"

class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = "__all__"

class ProjectSerializer(serializers.ModelSerializer):
    technology_list = serializers.SerializerMethodField()
    class Meta:
        model = Project
        fields = ["id", "title", "slug", "short_description", "description", "technologies",
                  "technology_list", "project_url", "github_url", "image_url", "is_featured", "updated_at"]
    def get_technology_list(self, obj):
        return [x.strip() for x in obj.technologies.split(",") if x.strip()]

class ExperienceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Experience
        fields = "__all__"

class EducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Education
        fields = "__all__"

class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "message"]
