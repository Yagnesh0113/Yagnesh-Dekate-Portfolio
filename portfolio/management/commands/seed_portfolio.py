from django.core.management.base import BaseCommand
from portfolio.models import Profile, Skill, Project, Experience, Education

class Command(BaseCommand):
    help = "Create editable starter portfolio content. Safe to run more than once."

    def handle(self, *args, **options):
        Profile.objects.get_or_create(
            full_name="Yagnesh Dekate",
            defaults={
                "headline": "Python & Django Developer | Django REST Framework | AWS & DevOps",
                "summary": (
                    "Python/Django Developer with 3+ years of experience building secure web applications "
                    "and RESTful APIs using Python, Django, Django REST Framework and SQL databases. "
                    "Experienced in authentication, payment gateway integrations, database design, testing, "
                    "debugging and cloud deployment. Also brings application-security knowledge and a growing "
                    "focus on Linux, AWS and DevOps practices."
                ),
                "location": "Besa, Nagpur, Maharashtra, India",
                "email": "yagneshd1301@gmail.com",
                "phone": "+91 9767862278",
            },
        )

        skill_rows = [
            ("Python", "Backend"), ("Django", "Backend"), ("Django REST Framework", "Backend"),
            ("JavaScript", "Frontend"), ("HTML5", "Frontend"), ("CSS3", "Frontend"),
            ("PostgreSQL", "Database"), ("MySQL", "Database"), ("MongoDB", "Database"), ("Redis", "Database"),
            ("AWS", "Cloud & DevOps"), ("Linux", "Cloud & DevOps"), ("Git & GitHub", "Tools"),
            ("REST APIs", "Backend"), ("JWT / OAuth", "Backend"), ("Docker fundamentals", "Cloud & DevOps"),
            ("Nginx", "Cloud & DevOps"), ("OpenCV", "Tools"), ("Application Security", "Security"),
        ]
        for i, (name, category) in enumerate(skill_rows):
            Skill.objects.get_or_create(name=name, defaults={"category": category, "sort_order": i})

        project_rows = [
            ("Facial Recognition & Attendance System", "facial-recognition-attendance",
             "A facial-authentication and attendance project exploring camera-based identity verification.",
             "Django, Django REST Framework, JavaScript, OpenCV, AWS Rekognition"),
            ("E-commerce Platform", "ecommerce-platform",
             "An e-commerce web application with backend-driven features and payment integration.",
             "Python, Django, Django REST Framework, SQL, Stripe, Razorpay"),
            ("Real Estate Marketplace", "real-estate-marketplace",
             "A real-estate web application for presenting property information and connecting frontend experiences to backend APIs.",
             "Python, Django, REST APIs, SQL, JavaScript"),
            ("Afisado", "afisado",
             "A web development project. Update this description with the exact features and outcome before publishing.",
             "Python, Django, JavaScript"),
            ("Scrolly", "scrolly",
             "A web development project. Update this description with the exact features and outcome before publishing.",
             "Python, Django, JavaScript"),
        ]
        for title, slug, desc, tech in project_rows:
            Project.objects.get_or_create(
                slug=slug,
                defaults={"title": title, "short_description": desc, "technologies": tech,
                          "is_featured": True, "show_on_resume": True, "is_published": True},
            )

        experience_rows = [
            ("Freelance Django Developer", "Self-employed", "Nagpur, MH",
             "Sep 2023", "Jan 2024 & Feb 2025 - Present",
             "Designed and built web applications for independent clients using Python and Django. Delivered REST API integrations and database-backed features on a project basis."),
            ("Jr. Django Developer", "Leo Coders Pvt. Ltd.", "Nagpur, MH",
             "Dec 2022", "Sep 2023",
             "Developed RESTful APIs using Python and Django, integrated Stripe and Razorpay, deployed Django applications, and performed testing, debugging and optimization."),
            ("Jr. Django Developer", "Snable SaaS Org.", "Nagpur, MH",
             "Jun 2022", "Dec 2022",
             "Built Django web applications and implemented JWT/OAuth-based authentication and authorization for multi-tenant access."),
            ("Web Developer (Training)", "APS Micro-tech Pvt. Ltd.", "Nagpur, MH",
             "Dec 2021", "Jun 2022",
             "Built responsive web applications, used Git and GitHub, and participated in code reviews and debugging."),
            ("Cyber Security Specialist (Internship)", "First Quadrant Labs", "Remote",
             "Jul 2024", "Jan 2025",
             "Worked on penetration testing, vulnerability assessments and network security analysis; documented risks and mitigation strategies."),
        ]
        for i, row in enumerate(experience_rows):
            role, company, location, start, end, desc = row
            Experience.objects.get_or_create(role=role, company=company, defaults={
                "location": location, "start_date": start, "end_date": end,
                "description": desc, "sort_order": i,
            })

        education_rows = [
            ("MCM", "Nagpur University (RTMNU)", "Jul 2022 - Jan 2024"),
            ("PGDCCA", "Nagpur University (RTMNU)", "Sep 2021 - Jun 2022"),
            ("BCCA", "Nagpur University (RTMNU)", "Jun 2016 - May 2021"),
        ]
        for i, row in enumerate(education_rows):
            qualification, institution, period = row
            Education.objects.get_or_create(qualification=qualification, institution=institution,
                                            defaults={"period": period, "sort_order": i})

        self.stdout.write(self.style.SUCCESS(
            "Starter portfolio content created. Review/edit project descriptions, links and all profile details in Django Admin."
        ))
