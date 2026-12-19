from django.urls import path
from .views import (
    PortfolioDataAPIView, ContactAPIView, ResumePDFAPIView,
    AdminSkillListCreate, AdminSkillDetail, AdminProjectListCreate, AdminProjectDetail,
    AdminExperienceListCreate, AdminEducationListCreate, AdminProfileAPIView,
)
urlpatterns = [
    # path("", Home, name="home"),
    path("portfolio/", PortfolioDataAPIView.as_view(), name="portfolio-data"),
    path("contact/", ContactAPIView.as_view(), name="contact"),
    path("resume/", ResumePDFAPIView.as_view(), name="resume-pdf"),
    path("manage/profile/", AdminProfileAPIView.as_view(), name="manage-profile"),
    path("manage/skills/", AdminSkillListCreate.as_view(), name="manage-skills"),
    path("manage/skills/<int:pk>/", AdminSkillDetail.as_view(), name="manage-skill-detail"),
    path("manage/projects/", AdminProjectListCreate.as_view(), name="manage-projects"),
    path("manage/projects/<int:pk>/", AdminProjectDetail.as_view(), name="manage-project-detail"),
    path("manage/experience/", AdminExperienceListCreate.as_view(), name="manage-experience"),
    path("manage/education/", AdminEducationListCreate.as_view(), name="manage-education"),
]
