"""
Portfolio views — Projects, Case Studies, Virtual Tours.
"""
from django.db.models import Q
from django.http import Http404
from django.shortcuts import render, get_object_or_404

from .models import Sector, Project, CaseStudy
from apps.seo.i18n import canonical_redirect
from apps.seo.models import PageSEO


def project_list(request):
    """Filterable portfolio grid."""
    sectors = Sector.objects.all()
    sector_slug = request.GET.get('sector')

    projects = Project.objects.select_related('sector').all()
    if sector_slug:
        projects = projects.filter(
            Q(sector__slug_fr=sector_slug) |
            Q(sector__slug_en=sector_slug) |
            Q(sector__slug_ar=sector_slug)
        )

    try:
        page_seo = PageSEO.objects.get(page_identifier='portfolio')
    except PageSEO.DoesNotExist:
        page_seo = None

    return render(request, 'portfolio/project_list.html', {
        'projects': projects,
        'sectors': sectors,
        'active_sector': sector_slug,
        'page_seo': page_seo,
        'page_identifier': 'portfolio',
    })


def project_detail(request, slug):
    """Project detail with gallery and virtual tour."""
    project = get_object_or_404(
        Project.objects.select_related('sector'),
        Q(slug_fr=slug) | Q(slug_en=slug) | Q(slug_ar=slug)
    )
    redirect = canonical_redirect(request, project)
    if redirect:
        return redirect
    gallery = project.gallery_images.all()
    related_projects = Project.objects.filter(
        sector=project.sector
    ).exclude(pk=project.pk)[:3]

    return render(request, 'portfolio/project_detail.html', {
        'project': project,
        'gallery': gallery,
        'related_projects': related_projects,
        'project_services': list(project.services.filter(is_active=True)),
        'page_identifier': 'project_detail',
    })


def casestudy_list(request):
    """Case studies listing."""
    case_studies = CaseStudy.objects.select_related('sector', 'project').all()

    try:
        page_seo = PageSEO.objects.get(page_identifier='case_studies')
    except PageSEO.DoesNotExist:
        page_seo = None

    return render(request, 'portfolio/casestudy_list.html', {
        'case_studies': case_studies,
        'casestudies': case_studies,  # backward compatibility with template
        'page_seo': page_seo,
        'page_identifier': 'case_studies',
    })


def casestudy_detail(request, slug):
    """Case study detail — Problem / Importance / Result / Efficiency."""
    by_slug = Q(slug_fr=slug) | Q(slug_en=slug) | Q(slug_ar=slug)
    case_study = CaseStudy.objects.select_related('sector', 'project').filter(by_slug).first()
    if case_study is None:
        # Legacy links pointed to /etudes-de-cas/<project-slug>/ although the content
        # lives under /realisations/<project-slug>/ -> permanent redirect, not a 404.
        project = Project.objects.filter(by_slug).first()
        if project is not None:
            return canonical_redirect(request, project)
        raise Http404('Case study not found')
    redirect = canonical_redirect(request, case_study)
    if redirect:
        return redirect
    other_studies = CaseStudy.objects.exclude(pk=case_study.pk)[:3]

    return render(request, 'portfolio/casestudy_detail.html', {
        'case_study': case_study,
        'casestudy': case_study, # backward compatibility
        'other_studies': other_studies,
        'page_identifier': 'casestudy_detail',
    })


def virtual_tours(request):
    """Virtual tours page — list projects with 360° tours."""
    projects = Project.objects.filter(has_virtual_tour=True).select_related('sector')

    try:
        page_seo = PageSEO.objects.get(page_identifier='virtual_tours')
    except PageSEO.DoesNotExist:
        page_seo = None

    return render(request, 'portfolio/virtual_tours.html', {
        'projects': projects,
        'page_seo': page_seo,
        'page_identifier': 'virtual_tours',
    })
