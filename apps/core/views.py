"""
Core views — Home, About, Legal pages, Error handlers.
"""
from django.db.models import Q
from django.shortcuts import render, get_object_or_404
from django.utils.translation import gettext_lazy as _
from django.views.decorators.cache import cache_page

from .models import (
    TeamMember, Value, Strength, ProcessStep, HeroSlide, StrategicSuccess, Promotion,
    Testimonial, ClientLogo
)
from apps.services.models import Service, City
from apps.portfolio.models import Project, CaseStudy
from apps.blog.models import Article
from apps.seo.models import PageSEO


def get_page_seo(page_identifier):
    """Retrieve SEO data for a static page."""
    try:
        return PageSEO.objects.get(page_identifier=page_identifier)
    except PageSEO.DoesNotExist:
        return None


def home(request):
    """Home page — hero, services, strengths, case studies, CTA."""
    services = Service.objects.filter(is_active=True)[:6]
    strengths = Strength.objects.all()[:8]
    projects = Project.objects.filter(is_featured=True)[:4]
    case_studies = CaseStudy.objects.all()[:3]
    values = Value.objects.all()[:4]
    process_steps = ProcessStep.objects.all()
    hero_slides = HeroSlide.objects.filter(active=True)
    strategic_successes = list(StrategicSuccess.objects.filter(is_active=True))
    if not strategic_successes:
        from django.utils.translation import get_language
        lang = (get_language() or 'fr')[:2]
        # Fallback mirrors the 4 entries seeded by migration 0016 and only uses
        # images that actually exist in static/img/strategic/ (no broken images).
        fallback = [
            ('Projet immobilier', 'Real estate project', 'مشروع عقاري',
             "Les acheteurs veulent se projeter avant d'investir.",
             'Buyers want to envision before investing.',
             'يريد المشترون التصور قبل الاستثمار.',
             'fas fa-building', 'projet-immobilier.jpg'),
            ('Villa en construction', 'Villa under construction', 'فيلا قيد الإنشاء',
             "Le client veut visualiser le résultat final pour s'engager.",
             'The client wants to visualize the final result before committing.',
             'يرغب العميل في معاينة النتيجة النهائية بكل ثقة قبل الالتزام.',
             'fas fa-home', 'villa-en-construction.jpg'),
            ('Magasin ou concept-store', 'Store or concept store', 'متجر أو مساحة تجارية',
             'Attirer les clients dès la phase de pré-lancement.',
             'Attract customers from the pre-launch phase.',
             'جذب الزوار وبناء الترقب منذ مرحلة ما قبل الافتتاح.',
             'fas fa-store', 'magasin-concept-store.jpg'),
            ('Événementiel & Salons', 'Events & Exhibitions', 'فعاليات ومعارض',
             'Séduire et engager un public exigeant.',
             'Captivate and engage a demanding audience.',
             'إبهار الجمهور واستقطاب اهتمام الشركاء بتجارب ثلاثية الأبعاد تفاعلية.',
             'fas fa-calendar-check', 'evenementiel.jpg'),
        ]
        idx = {'fr': 0, 'en': 1, 'ar': 2}.get(lang, 0)
        strategic_successes = [
            {
                'title': row[idx],
                'importance': row[3 + idx],
                'get_font_awesome_icon': row[6],
                'get_image_url': '/static/img/strategic/' + row[7].replace('.jpg', '.webp'),
            }
            for row in fallback
        ]
    
    promotions = list(Promotion.objects.filter(is_active=True).order_by('order'))
    testimonials = Testimonial.objects.filter(is_active=True)
    client_logos = ClientLogo.objects.filter(is_active=True)
    team_members = TeamMember.objects.all()

    context = {
        'services': services,
        'strengths': strengths,
        'featured_projects': projects,
        'case_studies': case_studies,
        'values': values,
        'process_steps': process_steps,
        'hero_slides': hero_slides,
        'strategic_successes': strategic_successes,
        'promotions': promotions,
        'testimonials': testimonials,
        'client_logos': client_logos,
        'team_members': team_members,
        'page_seo': get_page_seo('home'),
        'page_identifier': 'home',
    }
    return render(request, 'core/home.html', context)


def about(request):
    """About page — history, team, values, methodology."""
    team_members = TeamMember.objects.all()
    values = Value.objects.all()
    process_steps = ProcessStep.objects.all()
    strengths = Strength.objects.all()
    testimonials = Testimonial.objects.filter(is_active=True)
    client_logos = ClientLogo.objects.filter(is_active=True)
    
    context = {
        'team_members': team_members,
        'values': values,
        'process_steps': process_steps,
        'strengths': strengths,
        'testimonials': testimonials,
        'client_logos': client_logos,
        'page_seo': get_page_seo('about'),
        'page_identifier': 'about',
    }
    return render(request, 'core/about.html', context)


def legal_notices(request):
    """Mentions légales page."""
    return render(request, 'core/legal_notices.html', {
        'page_seo': get_page_seo('legal'),
        'page_identifier': 'legal',
    })


def privacy_policy(request):
    """Politique de confidentialité page."""
    return render(request, 'core/privacy_policy.html', {
        'page_seo': get_page_seo('privacy'),
        'page_identifier': 'privacy',
    })


def cookie_policy(request):
    """Politique de cookies page."""
    return render(request, 'core/cookie_policy.html', {
        'page_seo': get_page_seo('cookies'),
        'page_identifier': 'cookies',
    })


def html_sitemap(request):
    """HTML Sitemap page for visitors and search engines."""
    services = Service.objects.filter(is_active=True)
    cities = City.objects.filter(is_published=True).order_by('order')
    projects = Project.objects.all()[:12]
    case_studies = CaseStudy.objects.all()
    active_promotions = Promotion.objects.filter(is_active=True)
    articles = Article.objects.filter(is_published=True)[:10]

    return render(request, 'core/html_sitemap.html', {
        'services': services,
        'cities': cities,
        'projects': projects,
        'case_studies': case_studies,
        'promotions': active_promotions,
        'articles': articles,
        'page_seo': get_page_seo('sitemap'),
        'page_identifier': 'html_sitemap',
    })


def promotions(request):
    """Promotions list/grid page."""
    active_promotions = Promotion.objects.filter(is_active=True).order_by('order')
    return render(request, 'core/promotions_list.html', {
        'promotions': active_promotions,
        'page_seo': get_page_seo('promotions'),
        'page_identifier': 'promotions',
    })


def promotion_detail(request, slug):
    """Promotion detail landing page."""
    promotion = get_object_or_404(
        Promotion,
        slug=slug,
        is_active=True
    )
    included_services = promotion.included_services.filter(is_active=True)
    all_services = Service.objects.filter(is_active=True) if promotion.is_customizable else None
    return render(request, 'core/promotion_detail.html', {
        'promotion': promotion,
        'deliverables': promotion.deliverables.all(),
        'comparisons': promotion.comparisons.all(),
        'steps': promotion.steps.all(),
        'included_services': included_services,
        'all_services': all_services,
        'page_identifier': 'promotion_detail',
    })


def custom_404(request, exception):
    """Custom 404 error page."""
    return render(request, 'core/404.html', {'noindex': True, 'no_alternates': True, 'page_identifier': '404'}, status=404)


def custom_500(request):
    """Custom 500 error page."""
    try:
        return render(request, 'core/500.html', {'noindex': True, 'no_alternates': True}, status=500)
    except Exception:
        from django.http import HttpResponseServerError
        return HttpResponseServerError('<h1>Server Error (500)</h1>')
