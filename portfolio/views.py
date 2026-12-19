from io import BytesIO
from xml.sax.saxutils import escape
from django.conf import settings
from django.core.mail import send_mail, EmailMessage
from django.http import HttpResponse
from django.utils.html import strip_tags
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether
from .models import Profile, Skill, Project, Experience, Education
from .serializers import (ProfileSerializer, SkillSerializer, ProjectSerializer,
                          ExperienceSerializer, EducationSerializer, ContactMessageSerializer)


class PortfolioDataAPIView(APIView):
    permission_classes = [AllowAny]
    def get(self, request):
        profile = Profile.objects.first()
        return Response({
            "profile": ProfileSerializer(profile).data if profile else {},
            "skills": SkillSerializer(Skill.objects.filter(is_active=True), many=True).data,
            "projects": ProjectSerializer(Project.objects.filter(is_published=True), many=True).data,
            "experience": ExperienceSerializer(Experience.objects.all(), many=True).data,
            "education": EducationSerializer(Education.objects.all(), many=True).data,
        })

class ContactAPIView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        serializer = ContactMessageSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        msg = serializer.save()
        profile = Profile.objects.first()
        recipient = settings.ADMIN_NOTIFICATION_EMAIL or (profile.email if profile else "")
        # Email notification
        email_sent = False
        if recipient:
            body = (
                f"New portfolio contact\n\n" 
                f"Name: {msg.name}\n"
                f"Email: {msg.email}\n"
                f"Subject: {msg.subject}\n\n"
                f"Message:\n{msg.message}"
            )
            
            try:
                email = EmailMessage(
                    subject=f"Portfolio Contact: {msg.subject or msg.name}",
                    body=body,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[recipient],
                    reply_to=[msg.email],
                )
                email.send(fail_silently=False)
            except Exception:
                # Message is still safely stored in the database; inspect server logs/email settings.
                pass
        return Response({"detail": "Thanks! Your message has been received."}, status=status.HTTP_201_CREATED)

class AdminModelMixin:
    permission_classes = [IsAdminUser]

class AdminSkillListCreate(AdminModelMixin, generics.ListCreateAPIView):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer

class AdminSkillDetail(AdminModelMixin, generics.RetrieveUpdateDestroyAPIView):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer

class AdminProjectListCreate(AdminModelMixin, generics.ListCreateAPIView):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer

class AdminProjectDetail(AdminModelMixin, generics.RetrieveUpdateDestroyAPIView):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer

class AdminExperienceListCreate(AdminModelMixin, generics.ListCreateAPIView):
    queryset = Experience.objects.all()
    serializer_class = ExperienceSerializer

class AdminEducationListCreate(AdminModelMixin, generics.ListCreateAPIView):
    queryset = Education.objects.all()
    serializer_class = EducationSerializer

class AdminProfileAPIView(AdminModelMixin, APIView):
    def get(self, request):
        obj = Profile.objects.first()
        return Response(ProfileSerializer(obj).data if obj else {})
    def put(self, request):
        obj = Profile.objects.first()
        serializer = ProfileSerializer(obj, data=request.data) if obj else ProfileSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

class ResumePDFAPIView(APIView):

    permission_classes = [AllowAny]

    def get(self, request):

        profile = Profile.objects.first()

        if not profile:
            return Response(
                {"detail": "Please add profile information first."},
                status=404
            )

        skills = Skill.objects.filter(
            is_active=True
        ).order_by("category", "sort_order")

        projects = Project.objects.filter(
            is_published=True,
            show_on_resume=True
        ).order_by(
            "-is_featured",
            "-updated_at"
        )[:5]

        experience = Experience.objects.all().order_by("sort_order")

        education = Education.objects.all().order_by("sort_order")

        # Separate professional experience and additional training
        additional_items = [
            item for item in experience
            if any(word in item.role.lower()
                   for word in ["intern", "training", "cyber security"])
        ]

        professional_items = [
            item for item in experience
            if item not in additional_items
        ]

        buffer = BytesIO()

        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=17 * mm,
            leftMargin=17 * mm,
            topMargin=12 * mm,
            bottomMargin=12 * mm,
            title=f"{profile.full_name} - Resume",
            author=profile.full_name,
        )

        styles = getSampleStyleSheet()

        # Main name
        name_style = ParagraphStyle(
            "ResumeName",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=18,
            leading=22,
            alignment=TA_CENTER,
            textColor=colors.black,
            spaceAfter=3,
        )

        # Contact details
        contact_style = ParagraphStyle(
            "ResumeContact",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=12,
            alignment=TA_CENTER,
            textColor=colors.black,
        )

        # Section headings
        heading_style = ParagraphStyle(
            "ResumeHeading",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=10,
            leading=13,
            textColor=colors.black,
            alignment=TA_LEFT,
            spaceBefore=8,
            spaceAfter=3,
            keepWithNext=True,
        )

        # Normal paragraph
        body_style = ParagraphStyle(
            "ResumeBody",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=11.5,
            textColor=colors.black,
            spaceAfter=3,
        )

        # Experience / project title
        title_style = ParagraphStyle(
            "ResumeItemTitle",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.5,
            leading=11,
            textColor=colors.black,
            spaceBefore=4,
            spaceAfter=2,
            keepWithNext=True,
        )

        # Bullet text
        bullet_style = ParagraphStyle(
            "ResumeBullet",
            parent=body_style,
            leftIndent=12,
            firstLineIndent=-9,
            bulletIndent=0,
            spaceAfter=2,
        )

        story = []

        # Helper: safely format dynamic text
        def safe(value):
            return escape(str(value or ""))

        # Helper: section heading with horizontal line
        def add_section(title):

            story.append(Spacer(1, 4))

            story.append(
                Paragraph(
                    safe(title.upper()),
                    heading_style
                )
            )

            story.append(
                HRFlowable(
                    width="100%",
                    thickness=0.8,
                    color=colors.HexColor("#222222"),
                    spaceBefore=1,
                    spaceAfter=5,
                )
            )

        # Helper: bullet points
        def add_bullets(description):

            lines = [
                line.strip().lstrip("•●- ").strip()
                for line in (description or "").splitlines()
                if line.strip()
            ]

            # If description is a single paragraph, show it as one bullet
            if not lines:
                return

            for line in lines:
                story.append(
                    Paragraph(
                        "• " + safe(line),
                        bullet_style
                    )
                )

        # ------------------------------------------------
        # HEADER
        # ------------------------------------------------

        story.append(
            Paragraph(
                safe(profile.full_name),
                name_style
            )
        )

        contact = (
            f'{safe(profile.location)} | '
            f'{safe(profile.phone)} | '
            f'{safe(profile.email)}'
        )

        story.append(
            Paragraph(contact, contact_style)
        )

        # Clickable LinkedIn and GitHub links
        social_links = []

        if profile.linkedin_url:
            social_links.append(
                f'<link href="{safe(profile.linkedin_url)}" '
                f'color="black">LinkedIn</link>'
            )

        if profile.github_url:
            social_links.append(
                f'<link href="{safe(profile.github_url)}" '
                f'color="black">GitHub</link>'
            )

        if social_links:
            story.append(
                Paragraph(
                    " &nbsp; | &nbsp; ".join(social_links),
                    contact_style
                )
            )

        story.append(
            HRFlowable(
                width="100%",
                thickness=1,
                color=colors.black,
                spaceBefore=9,
                spaceAfter=5,
            )
        )

        # ------------------------------------------------
        # PROFESSIONAL SUMMARY
        # ------------------------------------------------

        add_section("Professional Summary")

        summary = (
            profile.summary or
            "Python/Django Developer experienced in building "
            "web applications and REST APIs."
        )

        story.append(
            Paragraph(
                safe(summary),
                body_style
            )
        )

        # ------------------------------------------------
        # TECHNICAL SKILLS
        # ------------------------------------------------

        if skills.exists():

            add_section("Technical Skills")

            grouped_skills = {}

            for skill in skills:

                grouped_skills.setdefault(
                    skill.category,
                    []
                ).append(skill.name)

            for category, names in grouped_skills.items():

                text = (
                    f"<b>{safe(category)}:</b> "
                    f"{safe(', '.join(names))}"
                )

                story.append(
                    Paragraph(
                        "• &nbsp; " + text,
                        bullet_style
                    )
                )

        # ------------------------------------------------
        # EDUCATION
        # ------------------------------------------------

        if education.exists():

            add_section("Education")

            for item in education:

                story.append(
                    Paragraph(
                        f"<b>{safe(item.qualification)}</b> "
                        f"| {safe(item.institution)} "
                        f"| {safe(item.period)}",
                        body_style
                    )
                )

        # ------------------------------------------------
        # PROFESSIONAL EXPERIENCE
        # ------------------------------------------------

        if professional_items:

            add_section("Professional Experience")

            for item in professional_items:

                title = (
                    f"<b>{safe(item.role)}</b> "
                    f"| {safe(item.company)}, "
                    f"{safe(item.location)} "
                    f"| {safe(item.start_date)} - "
                    f"{safe(item.end_date)}"
                )

                story.append(
                    Paragraph(title, title_style)
                )

                add_bullets(item.description)

                story.append(Spacer(1, 5))

        # ------------------------------------------------
        # ADDITIONAL EXPERIENCE & TRAINING
        # ------------------------------------------------

        if additional_items:

            add_section("Additional Experience & Training")

            for item in additional_items:

                title = (
                    f"<b>{safe(item.role)}</b> "
                    f"| {safe(item.company)} "
                    f"| {safe(item.start_date)} - "
                    f"{safe(item.end_date)}"
                )

                story.append(
                    Paragraph(title, title_style)
                )

                add_bullets(item.description)

        # ------------------------------------------------
        # SELECTED PROJECTS - TOP 5
        # ------------------------------------------------

        if projects:

            add_section("Selected Projects")

            for index, project in enumerate(projects, start=1):

                story.append(
                    Paragraph(
                        f"<b>{index}. {safe(project.title)}</b> "
                        f"| {safe(project.technologies)}",
                        title_style
                    )
                )

                story.append(
                    Paragraph(
                        safe(
                            project.description
                            or project.short_description
                        ),
                        body_style
                    )
                )

        # ------------------------------------------------
        # ADDITIONAL INFORMATION
        # ------------------------------------------------

        # Languages can be stored in Profile.languages
        languages = getattr(profile, "languages", "")

        if languages:

            add_section("Additional Information")

            story.append(
                Paragraph(
                    f"<b>Languages:</b> {safe(languages)}",
                    body_style
                )
            )

        # Generate PDF in memory
        doc.build(story)

        pdf = buffer.getvalue()
        buffer.close()

        response = HttpResponse(
            pdf,
            content_type="application/pdf"
        )

        response["Content-Disposition"] = (
            'inline; filename="Yagnesh_Dekate_Resume.pdf"'
        )

        response["Cache-Control"] = "no-store"

        return response
