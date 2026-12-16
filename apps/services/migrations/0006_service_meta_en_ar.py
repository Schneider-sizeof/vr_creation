"""
EN/AR meta titles and descriptions for the six services, written per page
intent (no prices, figures or promises). Only empty fields are filled: any
value already entered in the admin is kept.
"""
from django.db import migrations

META = {
    'modelisation-3d': {
        'meta_title_en': '3D Modeling & Architectural Rendering in Tangier',
        'meta_description_en': 'Photorealistic 3D renderings of interiors and exteriors for architects and property developers in Tangier and northern Morocco.',
        'meta_title_ar': 'النمذجة ثلاثية الأبعاد والإظهار المعماري في طنجة',
        'meta_description_ar': 'صور ثلاثية الأبعاد واقعية للداخل والخارج لفائدة المهندسين المعماريين والمنعشين العقاريين في طنجة وشمال المغرب.',
    },
    'visites-virtuelles': {
        'meta_title_en': '3D Virtual Tours for Off-Plan Property in Tangier',
        'meta_description_en': 'Interactive 3D virtual tours to present off-plan real estate projects on web, mobile and VR headsets, from your architectural plans.',
        'meta_title_ar': 'جولات افتراضية ثلاثية الأبعاد للعقارات قيد الإنجاز بطنجة',
        'meta_description_ar': 'جولات افتراضية تفاعلية انطلاقاً من التصاميم المعمارية لعرض مشاريعكم العقارية على الويب والهاتف ونظارات الواقع الافتراضي.',
    },
    'captures-360': {
        'meta_title_en': '360° Capture of Real Spaces in Tangier',
        'meta_description_en': 'High-definition 360° capture of showrooms, shops, hotels and construction sites in Tangier, ready to publish on your website.',
        'meta_title_ar': 'التصوير بزاوية 360° للفضاءات الحقيقية في طنجة',
        'meta_description_ar': 'تصوير عالي الدقة بزاوية 360° لصالات العرض والمحلات والفنادق والأوراش في طنجة، جاهز للنشر على موقعكم.',
    },
    'photographie': {
        'meta_title_en': 'Architectural & Drone Photography in Tangier',
        'meta_description_en': 'Architectural photography, construction progress shoots and aerial drone views for real estate and businesses in Tangier.',
        'meta_title_ar': 'التصوير المعماري والتصوير الجوي بالدرون في طنجة',
        'meta_description_ar': 'تصوير معماري وتوثيق تقدم الأوراش ولقطات جوية بالدرون للعقار والمقاولات في طنجة.',
    },
    'animation-motion-design': {
        'meta_title_en': '3D Animation & Motion Design in Tangier',
        'meta_description_en': 'Architectural 3D films, teasers and motion design to present real estate projects and brands in Tangier and Morocco.',
        'meta_title_ar': 'الرسوم المتحركة ثلاثية الأبعاد وموشن ديزاين في طنجة',
        'meta_description_ar': 'أفلام معمارية ثلاثية الأبعاد وإعلانات تشويقية وموشن ديزاين لعرض المشاريع العقارية والعلامات التجارية.',
    },
    'branding-visuel': {
        'meta_title_en': 'Branding & Visual Identity in Tangier',
        'meta_description_en': 'Visual identity for companies and real estate projects in Tangier: logo, brand guidelines and marketing materials.',
        'meta_title_ar': 'الهوية البصرية والعلامة التجارية في طنجة',
        'meta_description_ar': 'هوية بصرية للمقاولات والمشاريع العقارية في طنجة: شعار، دليل الهوية ودعائم تسويقية.',
    },
}


def fill(apps, schema_editor):
    Service = apps.get_model('services', 'Service')
    for slug, values in META.items():
        service = Service.objects.filter(slug_fr=slug).first()
        if service is None:
            continue
        changed = {k: v for k, v in values.items() if not getattr(service, k, None)}
        if changed:
            Service.objects.filter(pk=service.pk).update(**changed)


class Migration(migrations.Migration):
    dependencies = [('services', '0005_fix_case_study_links')]
    operations = [migrations.RunPython(fill, migrations.RunPython.noop)]
