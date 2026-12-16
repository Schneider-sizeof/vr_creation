"""
12 editorial briefs created as DRAFTS (never published automatically).

Each draft contains the search intent, an outline and the facts the team must
supply (real prices, real projects, verified figures). No price, statistic,
client or result is invented here. Publishing requires a human to write the
article, validate commercial information and switch the status to "Publié".
"""
from django.db import migrations
from django.utils import timezone

CATEGORIES = {
    'prix-budgets': ('Prix & budgets', 'Prices & budgets'),
    'immobilier': ('Immobilier', 'Real estate'),
    'tourisme-hotellerie': ('Tourisme & hôtellerie', 'Tourism & hospitality'),
    'guides-techniques': ('Guides techniques', 'Technical guides'),
}

HEADER = ("> **BROUILLON — brief éditorial.** À rédiger, relire et faire valider "
          "(prix, délais, exemples clients) avant toute publication. Ne pas publier en l'état.\n\n")

BRIEFS = [
    ('prix-modelisation-3d-maroc', 'prix-budgets', ['modelisation-3d'],
     'Prix d\'une modélisation 3D au Maroc : de quoi dépend le budget ?',
     'Les facteurs qui font varier le coût d\'une modélisation et d\'un rendu 3D architectural au Maroc, et comment préparer une demande de devis précise.',
     'prix modélisation 3D Maroc / tarif rendu 3D', 'Informationnelle → transactionnelle (préparer un devis)',
     ['Ce que comprend une prestation de modélisation 3D', 'Les facteurs de prix : surface, niveau de détail, nombre de vues, délais, révisions',
      'Intérieur, extérieur, aérien : différences de production', 'Les documents à fournir pour un devis rapide', 'Questions fréquentes'],
     'Grille de prix réelle validée par la direction (ou fourchettes officielles), délais standards, nombre de révisions inclus.'),
    ('prix-visite-virtuelle-360-maroc', 'prix-budgets', ['visites-virtuelles', 'captures-360'],
     'Prix d\'une visite virtuelle 360° au Maroc : comment est calculé un devis ?',
     'Surface, nombre de points de vue, hébergement, intégration : les éléments qui déterminent le prix d\'une visite virtuelle 360°.',
     'prix visite virtuelle 360 Maroc', 'Transactionnelle',
     ['Visite virtuelle réelle (captation) ou virtuelle 3D (bien sur plan)', 'Les éléments qui font le prix', 'Hébergement, mises à jour et intégration au site',
      'Comment comparer deux devis', 'Questions fréquentes'],
     'Tarifs ou fourchettes validés, conditions d\'hébergement, déplacements couverts (Tanger et région).'),
    ('vendre-sur-plan-avec-la-3d', 'immobilier', ['modelisation-3d', 'visites-virtuelles', 'animation-motion-design'],
     'Vendre un programme immobilier sur plan grâce à la 3D',
     'Comment les rendus, visites virtuelles et films 3D aident un promoteur à présenter un projet avant sa construction.',
     'vendre sur plan 3D / VEFA visualisation', 'Informationnelle (promoteurs)',
     ['Le défi de la vente sur plan', 'Quels supports 3D à quelle étape de la commercialisation', 'Bureau de vente, site web, réseaux sociaux : usages',
      'Préparer les plans et le planning de production', 'Questions fréquentes'],
     'Exemples de réalisations publiables (avec accord client). Aucun chiffre de vente sans source documentée.'),
    ('visites-virtuelles-hotels-riads', 'tourisme-hotellerie', ['visites-virtuelles', 'captures-360', 'photographie'],
     'Visites virtuelles pour hôtels et riads : présenter l\'établissement avant la réservation',
     'Chambres, espaces communs, terrasses : comment une visite 360° complète les photos d\'un hôtel ou d\'un riad.',
     'visite virtuelle hôtel / riad Maroc', 'Informationnelle (hôteliers)',
     ['Ce que le voyageur cherche avant de réserver', 'Visite 360° et photographie : complémentarité', 'Intégration site, Google, plateformes',
      'Organisation d\'une captation sans gêner l\'exploitation', 'Questions fréquentes'],
     'Réalisations hôtelières publiables, contraintes de captation, compatibilité Google Business Profile à confirmer.'),
    ('commercialisation-immobiliere-tanger', 'immobilier', ['modelisation-3d', 'visites-virtuelles', 'photographie'],
     'Commercialisation immobilière à Tanger : les supports visuels qui aident à vendre',
     'Panorama des supports visuels utiles pour commercialiser un bien ou un programme à Tanger et dans la région.',
     'commercialisation immobilière Tanger / marketing immobilier Tanger', 'Informationnelle locale',
     ['Le contexte de la région Tanger-Tétouan-Al Hoceïma (sans statistiques non sourcées)', 'Supports par type de bien', 'Diffusion : portails, réseaux, acheteurs à distance',
      'Erreurs fréquentes', 'Questions fréquentes'],
     'Toute donnée de marché doit être sourcée (ex. publication officielle) ; projets locaux publiables.'),
    ('guide-rendu-photorealiste', 'guides-techniques', ['modelisation-3d'],
     'Rendu photoréaliste : le guide pour réussir vos visuels d\'architecture',
     'Lumière, matériaux, cadrage, post-production : ce qui fait la différence entre un rendu 3D correct et un rendu photoréaliste.',
     'rendu photoréaliste / rendu 3D architecture', 'Informationnelle',
     ['Les étapes de production d\'un rendu', 'Lumière et matériaux', 'Cadrage et mise en scène', 'Post-production', 'Ce que le client doit valider à chaque étape'],
     'Logiciels réellement utilisés par l\'équipe, exemples avant/après autorisés.'),
    ('acheteurs-mre-visite-a-distance', 'immobilier', ['visites-virtuelles', 'modelisation-3d'],
     'Acheteurs MRE : faire visiter un bien à distance',
     'Comment visites virtuelles et visuels 3D permettent aux Marocains résidant à l\'étranger de découvrir un bien sans se déplacer.',
     'acheteurs MRE immobilier / visite à distance', 'Informationnelle (promoteurs, agences)',
     ['Les attentes des acheteurs à distance', 'Visite virtuelle, vidéo, visio accompagnée : comparaison', 'Multilingue : FR, AR, EN',
      'Conseils de diffusion', 'Questions fréquentes'],
     'Pas de chiffres sur les MRE sans source officielle ; retours d\'expérience clients autorisés uniquement.'),
    ('realite-virtuelle-tourisme-maroc', 'tourisme-hotellerie', ['visites-virtuelles', 'captures-360'],
     'Réalité virtuelle et tourisme au Maroc : usages concrets',
     'Sites patrimoniaux, hôtels, salons professionnels : des usages concrets de la VR et des visites 360° pour le tourisme.',
     'réalité virtuelle tourisme Maroc', 'Informationnelle',
     ['VR et visite 360° : définitions', 'Usages pour les établissements', 'Usages pour le patrimoine et les offices de tourisme', 'Salons et événements',
      'Contraintes techniques (casques, web, mobile)'],
     'Projets réels de l\'agence dans le tourisme ; ne citer aucune institution sans accord.'),
    ('visite-virtuelle-ou-video', 'guides-techniques', ['visites-virtuelles', 'animation-motion-design'],
     'Visite virtuelle ou vidéo : que choisir pour présenter un lieu ?',
     'Interactivité, narration, coût, diffusion : comparer visite virtuelle 360° et vidéo selon l\'objectif.',
     'visite virtuelle vs vidéo', 'Comparative',
     ['Ce que permet chaque format', 'Tableau comparatif selon l\'objectif', 'Combiner les deux', 'Questions fréquentes'],
     'Positionnement validé ; éviter toute affirmation chiffrée sur l\'engagement sans étude citée.'),
    ('digitaliser-un-showroom', 'guides-techniques', ['visites-virtuelles', 'captures-360', 'photographie'],
     'Digitaliser un showroom ou un magasin : visite virtuelle et contenus 360°',
     'Ouvrir son showroom en ligne : visite 360°, points d\'intérêt produits, intégration au site et aux réseaux.',
     'digitalisation showroom / magasin virtuel', 'Informationnelle (commerces)',
     ['Pourquoi présenter un showroom en ligne', 'Points d\'intérêt et fiches produits dans la visite', 'Mises à jour des collections',
      'Intégration et mesure (événements analytics)', 'Questions fréquentes'],
     'Fonctionnalités réellement proposées (hotspots, liens produits…) à confirmer.'),
    ('films-3d-promoteurs-immobiliers', 'immobilier', ['animation-motion-design', 'modelisation-3d'],
     'Films 3D pour promoteurs immobiliers : de l\'idée à la diffusion',
     'Scénario, durée, formats et diffusion d\'un film 3D de présentation d\'un programme immobilier.',
     'film 3D promoteur immobilier / animation 3D immobilier', 'Informationnelle → transactionnelle',
     ['Les objectifs d\'un film 3D', 'Étapes de production', 'Formats et durées selon la diffusion', 'Préparer le brief', 'Questions fréquentes'],
     'Délais de production réels, exemples de films publiables.'),
    ('generer-des-leads-qualifies-immobilier', 'immobilier', ['visites-virtuelles', 'modelisation-3d'],
     'Générer des leads qualifiés en immobilier avec des contenus immersifs',
     'Comment des contenus 3D et 360° bien intégrés aident à attirer des demandes de contact plus qualifiées.',
     'leads qualifiés immobilier', 'Informationnelle (marketing immobilier)',
     ['Qu\'est-ce qu\'un lead qualifié', 'Le rôle des visuels dans le parcours', 'Formulaires, WhatsApp, appels : mesurer chaque canal',
      'Exemple de parcours type (sans chiffres inventés)', 'Questions fréquentes'],
     'Aucun taux de conversion sans données clients réelles et autorisation.'),
]


def build_content(query, intent, outline, facts):
    body = HEADER
    body += f"**Requête cible :** {query}  \n**Intention :** {intent}\n\n"
    body += "## Plan proposé\n\n" + "\n".join(f"- {h}" for h in outline) + "\n\n"
    body += f"## Informations à fournir par l'équipe\n\n{facts}\n\n"
    body += "## Liens internes à prévoir\n\nVoir le champ « Services liés » + page Contact.\n"
    return body


def seed(apps, schema_editor):
    Article = apps.get_model('blog', 'Article')
    Category = apps.get_model('blog', 'Category')
    Service = apps.get_model('services', 'Service')
    cats = {}
    for slug, (fr, en) in CATEGORIES.items():
        cat = Category.objects.filter(slug_fr=slug).first() or Category.objects.filter(slug=slug).first()
        if cat is None:
            cat = Category.objects.create(name=fr, name_fr=fr, name_en=en, slug=slug, slug_fr=slug, slug_en=slug)
        cats[slug] = cat
    now = timezone.now()
    for slug, cat, services, title, excerpt, query, intent, outline, facts in BRIEFS:
        if Article.objects.filter(slug_fr=slug).exists() or Article.objects.filter(slug=slug).exists():
            continue
        content = build_content(query, intent, outline, facts)
        article = Article.objects.create(
            title=title, title_fr=title, slug=slug, slug_fr=slug,
            excerpt=excerpt, excerpt_fr=excerpt, content=content, content_fr=content,
            author='VR Creation', author_fr='VR Creation', category=cats[cat],
            published_date=now, status='draft', is_published=False, ai_generated=False,
        )
        article.related_services.set(Service.objects.filter(slug_fr__in=services))


def unseed(apps, schema_editor):
    Article = apps.get_model('blog', 'Article')
    Article.objects.filter(slug_fr__in=[b[0] for b in BRIEFS], status='draft').delete()


class Migration(migrations.Migration):
    dependencies = [
        ('blog', '0005_recompute_reading_time'),
        ('services', '0006_fix_case_study_links'),
    ]
    operations = [migrations.RunPython(seed, unseed)]
