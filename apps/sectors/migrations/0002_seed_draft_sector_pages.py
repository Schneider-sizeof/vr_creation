"""
Seed the 7 priority sector pages AS DRAFTS (status='draft').

Content rules applied: no client names, no figures, no prices, no testimonials,
no result claims. Texts describe the problems and the deliverables in general
terms and must be reviewed (and the Arabic version written) before publishing.
Existing pages with the same French slug are left untouched.
"""
from django.db import migrations

PAGES = [
    {
        'slug': 'promoteurs-immobiliers', 'icon': 'fas fa-city', 'order': 1, 'contact_sector': 'immobilier',
        'services': ['modelisation-3d', 'visites-virtuelles', 'animation-motion-design', 'lead-generation', 'branding-visuel'],
        'fr': {
            'title': 'Promoteurs immobiliers : commercialiser un programme avant sa construction',
            'meta_title': 'Supports 3D pour promoteurs immobiliers à Tanger',
            'meta_description': "Rendus 3D, visites virtuelles et films pour présenter un programme immobilier sur plan et préparer sa commercialisation à Tanger et dans le Nord.",
            'value_proposition': "Un programme vendu sur plan repose sur la capacité des acquéreurs à se projeter. Nous produisons les supports visuels qui rendent le projet lisible avant le premier coup de pioche : perspectives 3D, visite virtuelle des appartements témoins, film d'animation et supports de commercialisation cohérents.",
            'challenges': "Des acquéreurs qui peinent à se projeter à partir de plans 2D\nUn bureau de vente qui n'existe pas encore ou un appartement témoin coûteux à aménager\nDes acheteurs à distance (MRE, investisseurs) qui ne peuvent pas visiter\nDes supports marketing hétérogènes d'un intervenant à l'autre",
            'benefits': "Présenter le programme dès le lancement commercial, sans attendre le chantier\nDonner aux commerciaux des supports identiques sur tous les canaux\nPermettre une visite à distance par simple lien ou QR code\nRéutiliser les mêmes modèles 3D pour les plaquettes, le web, les réseaux sociaux et l'affichage de chantier",
            'deliverables': "Perspectives 3D intérieures et extérieures\nVisite virtuelle 3D des typologies d'appartements\nFilm d'animation architecturale\nPlans de masse et plans de vente illustrés\nVisuels pour panneaux de chantier, brochures et réseaux sociaux\nPage de présentation et campagne de génération de contacts",
            'faqs': [
                ("De quels documents avez-vous besoin pour démarrer ?", "Les plans architecturaux (DWG ou PDF), les façades, les coupes et les intentions de matériaux. Un échange avec l'architecte permet de lever les points non précisés sur les plans."),
                ("Peut-on présenter des appartements qui ne sont pas encore construits ?", "Oui. Les perspectives et la visite virtuelle sont produites à partir des plans : c'est précisément leur intérêt pour une vente sur plan."),
                ("Les visuels peuvent-ils être mis à jour si les plans évoluent ?", "Oui, les modèles 3D sont conservés et peuvent être modifiés. Le périmètre des modifications incluses est précisé dans le devis."),
            ],
        },
        'en': {
            'title': 'Real estate developers: market a development before it is built',
            'meta_title': '3D marketing assets for real estate developers in Tangier',
            'meta_description': '3D renderings, virtual tours and films to present an off-plan real estate development and prepare its sales launch in Tangier and Northern Morocco.',
            'value_proposition': 'Selling off-plan depends on how easily buyers can picture the future home. We produce the visual assets that make the project understandable before construction starts: 3D renderings, a virtual tour of the show apartments, an architectural film and consistent sales materials.',
            'challenges': "Buyers struggle to picture a home from 2D plans\nThe sales office does not exist yet, or a show apartment is costly to furnish\nRemote buyers (Moroccans abroad, investors) cannot visit\nMarketing materials differ from one supplier to another",
            'benefits': "Present the development from the sales launch, without waiting for the building site\nGive the sales team identical assets on every channel\nAllow remote visits with a simple link or QR code\nReuse the same 3D models for brochures, the website, social media and site hoardings",
            'deliverables': "Interior and exterior 3D renderings\n3D virtual tour of each apartment type\nArchitectural animation film\nIllustrated site and sales plans\nVisuals for site hoardings, brochures and social media\nLanding page and lead generation campaign",
            'faqs': [
                ('Which documents do you need to start?', 'Architectural plans (DWG or PDF), elevations, sections and material intentions. A discussion with the architect clarifies anything the plans do not specify.'),
                ('Can you present apartments that are not built yet?', 'Yes. Renderings and the virtual tour are produced from the plans, which is exactly what makes them useful for off-plan sales.'),
                ('Can the visuals be updated if the plans change?', 'Yes, the 3D models are kept and can be modified. The scope of included changes is specified in the quote.'),
            ],
        },
    },
    {
        'slug': 'architectes', 'icon': 'fas fa-drafting-compass', 'order': 2, 'contact_sector': 'architecture',
        'services': ['modelisation-3d', 'visites-virtuelles', 'animation-motion-design', 'photographie'],
        'fr': {
            'title': "Architectes : visualisation 3D pour présenter et faire valider vos projets",
            'meta_title': 'Rendu 3D et visualisation pour architectes à Tanger',
            'meta_description': "Perspectives photoréalistes, visites 3D et films pour présenter un projet à un maître d'ouvrage, un jury ou une commission, et photographier les ouvrages livrés.",
            'value_proposition': "Entre l'esquisse et la livraison, chaque étape demande de convaincre : un maître d'ouvrage, un jury de concours, une commission. Nous transformons vos plans en images et en parcours 3D fidèles à vos intentions, puis photographions l'ouvrage une fois livré pour alimenter vos références.",
            'challenges': "Des clients qui ne lisent pas les plans techniques\nDes délais de concours ou de présentation très courts\nLe besoin de comparer plusieurs variantes de matériaux ou d'ambiances\nDes références de projets livrés peu ou mal photographiées",
            'benefits': "Faire valider les choix de conception plus tôt\nComparer des variantes avant de figer le projet\nPrésenter le projet de manière immersive lors des réunions\nDisposer de photographies professionnelles des réalisations pour le portfolio de l'agence",
            'deliverables': "Perspectives 3D photoréalistes (intérieur, extérieur, aérien)\nVariantes de matériaux et d'éclairage\nVisite virtuelle 3D navigable\nFilm de présentation du projet\nPhotographie architecturale des ouvrages livrés",
            'faqs': [
                ("Travaillez-vous à partir de nos fichiers ?", "Oui, à partir des plans DWG, PDF ou de maquettes numériques existantes. Les formats précis sont à confirmer lors de l'étude du projet."),
                ("Pouvez-vous respecter une charte graphique de rendu ?", "Oui, cadrages, ambiances et post-production peuvent être alignés sur le style de rendu de votre agence."),
                ("Intervenez-vous pour photographier un bâtiment livré ?", "Oui, notre service de photographie couvre les intérieurs et extérieurs d'ouvrages achevés à Tanger et dans le Nord du Maroc."),
            ],
        },
        'en': {
            'title': 'Architects: 3D visualization to present and get projects approved',
            'meta_title': '3D rendering and visualization for architects in Tangier',
            'meta_description': 'Photorealistic renderings, 3D tours and films to present a project to a client, a jury or a committee, and photography of completed buildings.',
            'value_proposition': 'From sketch to handover, every stage requires convincing someone: a client, a competition jury, a planning committee. We turn your plans into images and 3D walkthroughs faithful to your design intent, then photograph the completed building for your references.',
            'challenges': "Clients who cannot read technical drawings\nVery short competition or presentation deadlines\nThe need to compare several material or lighting options\nCompleted projects that are rarely or poorly photographed",
            'benefits': "Get design choices approved earlier\nCompare options before freezing the design\nPresent the project immersively in meetings\nHave professional photographs of completed work for the practice portfolio",
            'deliverables': "Photorealistic 3D renderings (interior, exterior, aerial)\nMaterial and lighting variants\nNavigable 3D virtual tour\nProject presentation film\nArchitectural photography of completed buildings",
            'faqs': [
                ('Do you work from our files?', 'Yes, from DWG or PDF plans or existing digital models. Exact formats are confirmed when the project is reviewed.'),
                ('Can you follow a rendering style guide?', 'Yes, framing, atmospheres and post-production can follow your practice’s rendering style.'),
                ('Do you photograph completed buildings?', 'Yes, our photography service covers interiors and exteriors of completed buildings in Tangier and Northern Morocco.'),
            ],
        },
    },
    {
        'slug': 'hotels-tourisme', 'icon': 'fas fa-hotel', 'order': 3, 'contact_sector': 'tourisme',
        'services': ['captures-360', 'photographie', 'visites-virtuelles', 'animation-motion-design'],
        'fr': {
            'title': 'Hôtels, riads et tourisme : faire visiter votre établissement avant la réservation',
            'meta_title': 'Visite virtuelle et photo pour hôtels et riads au Maroc',
            'meta_description': "Captures 360°, photographie et films pour hôtels, riads et maisons d'hôtes du Nord du Maroc : montrer les chambres et les espaces avant la réservation.",
            'value_proposition': "Avant de réserver, un voyageur compare des photos. Une visite 360° de vos chambres, de votre patio ou de votre terrasse, accompagnée de photographies soignées, lui permet de se faire une idée juste de l'établissement et de choisir en confiance.",
            'challenges': "Des photos qui ne rendent pas compte des volumes et de l'ambiance\nDes clients qui hésitent entre plusieurs catégories de chambres\nDes espaces atypiques (riads, patios, terrasses) difficiles à montrer\nDes contenus visuels anciens sur les plateformes de réservation",
            'benefits': "Montrer chaque chambre et espace commun tel qu'il est\nRépondre en amont aux questions sur les volumes et les vues\nDisposer de visuels à jour pour le site, les réseaux sociaux et les partenaires\nIntégrer la visite sur votre site web par un simple code",
            'deliverables': "Visite virtuelle 360° des chambres et espaces communs\nPhotographie d'intérieur et d'architecture\nPrises de vue aériennes lorsque la réglementation le permet\nCourte vidéo de présentation\nCode d'intégration de la visite pour votre site",
            'faqs': [
                ("La capture perturbe-t-elle l'activité de l'établissement ?", "La prise de vue est planifiée avec vous, chambre par chambre, aux heures les plus calmes."),
                ("Les clients doivent-ils installer une application ?", "Non, la visite s'ouvre dans un navigateur web sur smartphone, tablette ou ordinateur."),
                ("Peut-on mettre la visite sur notre site ?", "Oui, nous fournissons un code d'intégration compatible avec la plupart des sites web."),
            ],
        },
        'en': {
            'title': 'Hotels, riads and tourism: let guests tour your property before booking',
            'meta_title': 'Virtual tours and photography for hotels and riads in Morocco',
            'meta_description': '360° captures, photography and films for hotels, riads and guesthouses in Northern Morocco: show rooms and spaces before guests book.',
            'value_proposition': 'Before booking, travellers compare photos. A 360° tour of your rooms, patio or rooftop, together with carefully shot photographs, gives them an accurate idea of your property so they can book with confidence.',
            'challenges': "Photos that do not convey space and atmosphere\nGuests hesitating between room categories\nUnusual spaces (riads, patios, rooftops) that are hard to show\nOutdated visuals on booking platforms",
            'benefits': "Show every room and common area as it really is\nAnswer questions about space and views in advance\nHave up-to-date visuals for the website, social media and partners\nEmbed the tour on your website with a simple code",
            'deliverables': "360° virtual tour of rooms and common areas\nInterior and architectural photography\nAerial shots where regulations allow\nShort presentation video\nEmbed code for your website",
            'faqs': [
                ('Does the shoot disrupt the property’s operations?', 'The shoot is scheduled with you, room by room, at the quietest times.'),
                ('Do guests need to install an app?', 'No, the tour opens in a web browser on a smartphone, tablet or computer.'),
                ('Can we put the tour on our website?', 'Yes, we provide an embed code compatible with most websites.'),
            ],
        },
    },
    {
        'slug': 'evenementiel', 'icon': 'fas fa-calendar-check', 'order': 4, 'contact_sector': 'evenementiel',
        'services': ['modelisation-3d', 'animation-motion-design', 'captures-360', 'photographie'],
        'fr': {
            'title': 'Événementiel et salons : visualiser un stand ou un événement avant le jour J',
            'meta_title': 'Stands 3D, captation 360° et contenus pour événements',
            'meta_description': "Modélisation 3D de stands et scénographies, captation 360°, photo et motion design pour agences événementielles, exposants et organisateurs de salons.",
            'value_proposition': "Un stand ou une scénographie se vend avant d'être monté. Nous modélisons vos espaces en 3D pour les faire valider, puis captons l'événement en photo, vidéo ou 360° pour prolonger sa visibilité après la clôture.",
            'challenges': "Des clients qui doivent valider un stand sans pouvoir le voir\nDes allers-retours coûteux entre conception et fabrication\nDes événements éphémères dont il ne reste que peu de contenus\nLe besoin de contenus rapides pour les réseaux sociaux",
            'benefits': "Faire valider l'implantation et les matériaux avant fabrication\nPrésenter plusieurs variantes de scénographie\nConserver une trace immersive de l'événement\nDisposer de contenus prêts à publier pendant et après l'événement",
            'deliverables': "Modélisation 3D de stands et de scénographies\nPerspectives et animations de présentation\nCaptation 360° de l'événement\nReportage photo\nMotion design et contenus courts pour les réseaux sociaux",
            'faqs': [
                ("Pouvez-vous modéliser un stand à partir d'un croquis ?", "Oui, à partir d'un croquis coté, d'un plan d'implantation ou d'un cahier des charges de l'organisateur."),
                ("La visite 360° reste-t-elle accessible après l'événement ?", "Oui, elle reste consultable en ligne selon les modalités d'hébergement définies dans le devis."),
                ("Couvrez-vous des événements hors de Tanger ?", "Oui, nous intervenons dans le Nord du Maroc ; les autres villes sont étudiées au cas par cas."),
            ],
        },
        'en': {
            'title': 'Events and exhibitions: visualize a booth or event before the big day',
            'meta_title': '3D booths, 360° capture and content for events',
            'meta_description': '3D modelling of booths and set designs, 360° capture, photography and motion design for event agencies, exhibitors and trade show organizers.',
            'value_proposition': 'A booth or set design is sold before it is built. We model your spaces in 3D to get them approved, then capture the event in photo, video or 360° to extend its visibility after it closes.',
            'challenges': "Clients who must approve a booth without seeing it\nCostly back-and-forth between design and fabrication\nShort-lived events that leave little content behind\nThe need for quick content for social media",
            'benefits': "Get layout and materials approved before fabrication\nPresent several set design options\nKeep an immersive record of the event\nHave ready-to-post content during and after the event",
            'deliverables': "3D modelling of booths and set designs\nPresentation renderings and animations\n360° capture of the event\nPhoto coverage\nMotion design and short content for social media",
            'faqs': [
                ('Can you model a booth from a sketch?', 'Yes, from a dimensioned sketch, a floor plan or the organizer’s specifications.'),
                ('Does the 360° tour stay online after the event?', 'Yes, it remains available online under the hosting terms set out in the quote.'),
                ('Do you cover events outside Tangier?', 'Yes, we work across Northern Morocco; other cities are considered case by case.'),
            ],
        },
    },
    {
        'slug': 'showrooms-commerces', 'icon': 'fas fa-store', 'order': 5, 'contact_sector': 'retail',
        'services': ['captures-360', 'photographie', 'branding-visuel', 'modelisation-3d'],
        'fr': {
            'title': 'Showrooms et commerces : ouvrir votre point de vente en ligne',
            'meta_title': 'Visite 360° de showroom et magasin à Tanger',
            'meta_description': "Visite virtuelle 360°, photographie et identité visuelle pour showrooms, concept-stores et commerces : faire découvrir le lieu et les produits en ligne.",
            'value_proposition': "Vos clients cherchent en ligne avant de se déplacer. Une visite 360° de votre showroom, des photographies de vos produits et une identité visuelle cohérente leur donnent envie de venir — ou de vous contacter directement.",
            'challenges': "Un lieu de vente que les clients découvrent seulement sur place\nDes produits mal mis en valeur sur le site et les réseaux sociaux\nUn aménagement de magasin à faire valider avant travaux\nUne identité visuelle qui ne reflète plus l'enseigne",
            'benefits': "Faire visiter le showroom à distance, à toute heure\nMettre en valeur produits et aménagements\nPrévisualiser un nouvel aménagement en 3D avant les travaux\nHarmoniser la communication en ligne et en magasin",
            'deliverables': "Visite virtuelle 360° du point de vente\nPhotographie de produits et d'intérieur\nModélisation 3D d'aménagement\nIdentité visuelle et supports print et digitaux",
            'faqs': [
                ("Combien de temps dure la capture d'un magasin ?", "Elle dépend de la surface et du nombre de points de vue ; la durée est estimée lors de la préparation du devis."),
                ("Peut-on ajouter des informations dans la visite ?", "Oui, des points d'intérêt (textes, liens, images) peuvent être ajoutés selon l'outil de visite retenu."),
                ("Pouvez-vous refaire uniquement nos photos produits ?", "Oui, chaque service peut être commandé séparément."),
            ],
        },
        'en': {
            'title': 'Showrooms and retail: open your store online',
            'meta_title': '360° showroom and store tours in Tangier',
            'meta_description': '360° virtual tours, photography and visual identity for showrooms, concept stores and shops: let customers discover your space and products online.',
            'value_proposition': 'Customers search online before they travel. A 360° tour of your showroom, product photography and a consistent visual identity make them want to visit, or contact you directly.',
            'challenges': "A store customers only discover on site\nProducts poorly showcased on the website and social media\nA store layout to approve before works start\nA visual identity that no longer reflects the brand",
            'benefits': "Let customers tour the showroom remotely, at any time\nShowcase products and interiors\nPreview a new layout in 3D before works\nAlign online and in-store communication",
            'deliverables': "360° virtual tour of the store\nProduct and interior photography\n3D layout modelling\nVisual identity and print and digital materials",
            'faqs': [
                ('How long does a store capture take?', 'It depends on the surface area and number of viewpoints; the duration is estimated when the quote is prepared.'),
                ('Can information be added inside the tour?', 'Yes, points of interest (text, links, images) can be added depending on the tour tool chosen.'),
                ('Can you redo only our product photos?', 'Yes, each service can be ordered separately.'),
            ],
        },
    },
    {
        'slug': 'industrie', 'icon': 'fas fa-industry', 'order': 6, 'contact_sector': 'autre',
        'services': ['modelisation-3d', 'animation-motion-design', 'captures-360', 'photographie'],
        'fr': {
            'title': 'Industrie : expliquer un site, un process ou un équipement en 3D',
            'meta_title': 'Modélisation et animation 3D pour l’industrie au Maroc',
            'meta_description': "Animation 3D, numérisation 360° de sites et photographie industrielle pour présenter une usine, un process ou un équipement à des clients ou partenaires.",
            'value_proposition': "Un site industriel ou un équipement complexe se comprend mal sur une fiche technique. La 3D et la captation 360° permettent de montrer un process, une ligne de production ou une installation de façon claire, sans organiser de visite physique.",
            'challenges': "Des process difficiles à expliquer à des clients ou investisseurs\nDes sites dont l'accès est restreint pour des raisons de sécurité\nDes équipements volumineux impossibles à transporter sur un salon\nDes besoins de supports pour la formation ou l'accueil",
            'benefits': "Présenter un site ou un équipement à distance\nExpliquer un fonctionnement par l'animation\nDisposer d'une visite 360° pour l'accueil et la formation\nProduire des supports réutilisables pour les salons et le web",
            'deliverables': "Modélisation et animation 3D d'équipements ou de process\nNumérisation 360° de sites\nPhotographie industrielle\nVidéos explicatives et motion design",
            'faqs': [
                ("Pouvez-vous travailler à partir de fichiers CAO ?", "Les formats exploitables sont vérifiés lors de l'étude ; à défaut, la modélisation peut être réalisée à partir de plans et de photos."),
                ("Comment sont gérées les règles de confidentialité et de sécurité du site ?", "Les conditions d'accès, de prise de vue et de diffusion sont définies avec vous avant l'intervention."),
                ("La visite 360° peut-elle rester privée ?", "Oui, la diffusion peut être limitée selon l'hébergement choisi."),
            ],
        },
        'en': {
            'title': 'Industry: explain a site, process or piece of equipment in 3D',
            'meta_title': '3D modelling and animation for industry in Morocco',
            'meta_description': '3D animation, 360° site capture and industrial photography to present a plant, process or equipment to clients or partners.',
            'value_proposition': 'An industrial site or complex equipment is hard to understand from a data sheet. 3D and 360° capture clearly show a process, a production line or an installation, without organizing a physical visit.',
            'challenges': "Processes that are hard to explain to clients or investors\nSites with restricted access for safety reasons\nLarge equipment that cannot be taken to a trade show\nNeeds for training or onboarding materials",
            'benefits': "Present a site or equipment remotely\nExplain how it works through animation\nHave a 360° tour for onboarding and training\nProduce reusable assets for trade shows and the web",
            'deliverables': "3D modelling and animation of equipment or processes\n360° site capture\nIndustrial photography\nExplainer videos and motion design",
            'faqs': [
                ('Can you work from CAD files?', 'Usable formats are checked during the review; otherwise modelling can be done from plans and photos.'),
                ('How are site confidentiality and safety rules handled?', 'Access, shooting and distribution conditions are agreed with you before any visit.'),
                ('Can the 360° tour remain private?', 'Yes, distribution can be restricted depending on the hosting chosen.'),
            ],
        },
    },
    {
        'slug': 'collectivites-patrimoine', 'icon': 'fas fa-landmark', 'order': 7, 'contact_sector': 'autre',
        'services': ['captures-360', 'photographie', 'visites-virtuelles', 'animation-motion-design'],
        'fr': {
            'title': 'Collectivités et patrimoine : valoriser et documenter les lieux',
            'meta_title': 'Visites 360° et 3D pour collectivités et patrimoine',
            'meta_description': "Numérisation 360°, photographie et restitutions 3D pour collectivités, musées et sites patrimoniaux du Nord du Maroc : documenter et rendre les lieux accessibles.",
            'value_proposition': "Médinas, monuments, équipements publics, musées : ces lieux gagnent à être accessibles en ligne, documentés et expliqués. Nous numérisons les espaces en 360°, les photographions et pouvons restituer en 3D des projets d'aménagement pour la concertation.",
            'challenges': "Des lieux fragiles ou difficiles d'accès pour certains publics\nLe besoin de documenter l'état d'un site à une date donnée\nDes projets d'aménagement à présenter aux habitants\nDes contenus touristiques à renouveler",
            'benefits': "Rendre un lieu visitable à distance pour tous les publics\nConserver une trace visuelle datée d'un site\nFaciliter la concertation sur un projet d'aménagement\nAlimenter la communication touristique et culturelle",
            'deliverables': "Visite virtuelle 360° de sites et de bâtiments\nPhotographie d'architecture et de patrimoine\nRestitution 3D de projets d'aménagement\nFilms de présentation",
            'faqs': [
                ("Pouvez-vous intervenir dans des lieux soumis à autorisation ?", "Oui, une fois les autorisations de prise de vue obtenues par le maître d'ouvrage ou avec son appui."),
                ("La visite peut-elle être intégrée à un site institutionnel ?", "Oui, par un code d'intégration ou un lien."),
                ("Proposez-vous des versions multilingues ?", "Les textes intégrés à la visite peuvent être fournis en plusieurs langues selon le projet."),
            ],
        },
        'en': {
            'title': 'Public bodies and heritage: showcase and document places',
            'meta_title': '360° and 3D tours for public bodies and heritage sites',
            'meta_description': '360° capture, photography and 3D reconstructions for local authorities, museums and heritage sites in Northern Morocco: document places and make them accessible.',
            'value_proposition': 'Medinas, monuments, public facilities and museums benefit from being accessible online, documented and explained. We capture spaces in 360°, photograph them and can render urban projects in 3D for public consultation.',
            'challenges': "Fragile places, or places hard to access for some visitors\nThe need to document the condition of a site at a given date\nUrban projects to present to residents\nTourism content that needs refreshing",
            'benefits': "Make a place visitable remotely for every audience\nKeep a dated visual record of a site\nSupport public consultation on an urban project\nFeed tourism and cultural communication",
            'deliverables': "360° virtual tour of sites and buildings\nArchitecture and heritage photography\n3D rendering of urban projects\nPresentation films",
            'faqs': [
                ('Can you work in places that require authorization?', 'Yes, once shooting permits have been obtained by the client or with their support.'),
                ('Can the tour be embedded on an institutional website?', 'Yes, with an embed code or a link.'),
                ('Do you offer multilingual versions?', 'Texts embedded in the tour can be provided in several languages depending on the project.'),
            ],
        },
    },
]


def seed(apps, schema_editor):
    SectorPage = apps.get_model('sectors', 'SectorPage')
    SectorFAQ = apps.get_model('sectors', 'SectorFAQ')
    Service = apps.get_model('services', 'Service')
    for data in PAGES:
        if SectorPage.objects.filter(slug_fr=data['slug']).exists() or SectorPage.objects.filter(slug=data['slug']).exists():
            continue
        page = SectorPage(slug=data['slug'], slug_fr=data['slug'], slug_en=data['slug'],
                          icon=data['icon'], order=data['order'], status='draft',
                          contact_sector=data['contact_sector'])
        for lang in ('fr', 'en'):
            for field in ('title', 'meta_title', 'meta_description', 'value_proposition',
                          'challenges', 'benefits', 'deliverables'):
                setattr(page, f'{field}_{lang}', data[lang][field])
        page.title = data['fr']['title']
        page.value_proposition = data['fr']['value_proposition']
        page.save()
        services = Service.objects.filter(slug_fr__in=data['services']) | Service.objects.filter(slug__in=data['services'])
        page.services.set(services.distinct())
        for idx, ((q_fr, a_fr), (q_en, a_en)) in enumerate(zip(data['fr']['faqs'], data['en']['faqs'])):
            SectorFAQ.objects.create(page=page, order=idx, question=q_fr, answer=a_fr,
                                     question_fr=q_fr, answer_fr=a_fr, question_en=q_en, answer_en=a_en)


class Migration(migrations.Migration):
    dependencies = [
        ('sectors', '0001_initial'),
        ('services', '0005_fix_case_study_links'),
    ]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
