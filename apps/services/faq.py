"""
Service FAQs — single source for the visible FAQ and its FAQPage JSON-LD.
msgids are identical to the former template strings, so existing translations (locale/*.po) still apply.
"""
from django.utils.translation import gettext_lazy as _

SERVICE_FAQS = {
    'modelisation-3d': [
        (_('Quels documents sont nécessaires pour démarrer un projet 3D ?'),
         _('Pour modéliser votre projet avec précision, nous avons besoin des plans architecturaux 2D (fichiers DWG ou PDF vectoriels), des façades, coupes et idéalement du plan de masse avec les intentions de matériaux.')),
        (_('Quels sont les délais de livraison des rendus 3D à Tanger ?'),
         _('En règle générale, un pack de rendus intérieurs ou extérieurs est livré sous 5 à 10 jours ouvrés avec un cycle de validation intermédiaire pour les ajustements.')),
        (_('Peut-on commander des modifications après la première version ?'),
         _('Oui, nos devis incluent toujours un cycle de retouches pour affiner les textures, éclairages, mobilier et végétations selon vos exigences.')),
    ],
    'visites-virtuelles': [
        (_("Quelle est la spécificité d'une visite virtuelle 3D sur plan ?"),
         _("La visite virtuelle 3D est créée avant même le début du chantier à partir des plans architecturaux. Elle permet à vos acheteurs en VEFA d'explorer les futurs appartements, duplex ou villas pièce par pièce et de se projeter immédiatement.")),
        (_('Comment les clients accèdent-ils à la visite virtuelle ?'),
         _("Aucune application n'est requise. Un simple lien web ou QR code permet de visiter depuis n'importe quel smartphone, tablette, ordinateur ou casque VR.")),
        (_('Peut-on intégrer la visite sur notre site web ?'),
         _("Oui, nous vous fournissons le code d'intégration iframe prêt à l'emploi et compatible avec tous les gestionnaires de contenu (WordPress, Django, etc.).")),
    ],
    'captures-360': [
        (_('Pour quels espaces recommandez-vous la capture 360° réelle ?'),
         _('Elle est idéale pour les espaces déjà construits : showrooms, magasins, restaurants, hôtels, résidences témoins achevées et le suivi technique de chantiers à Tanger et dans le Nord.')),
        (_('Combien de temps dure le tournage sur place ?'),
         _('Le scan 360° nécessite généralement 1 à 2 heures pour un espace de 100 à 250 m², sans perturber votre activité commerciale.')),
    ],
    'lead-generation': [
        (_('Comment garantissez-vous la qualité des prospects générés ?'),
         _("Nos campagnes intègrent des critères de ciblage stricts (revenus, intention d'achat, localisation Maroc & MRE) et des formulaires avec pré-qualification budgétaire avant transmission à votre équipe.")),
        (_('Quel est le délai pour lancer une première campagne ?'),
         _('Comptez environ 5 à 7 jours pour la création de la page de destination, la configuration des publicités et le paramétrage du suivi.')),
    ],
    '_default': [
        (_('Comment obtenir un devis personnalisé ?'),
         _('Contactez notre équipe via le formulaire de devis ou par téléphone. Nous étudions votre projet sous 24h et vous remettons une proposition détaillée.')),
        (_('Intervenez-vous en dehors de Tanger ?'),
         _('Oui, nous intervenons dans tout le Nord du Maroc (Tétouan, Chefchaouen, Asilah, Larache, Al Hoceima) et à distance pour les projets de modélisation 3D.')),
    ],
}


def get_service_faqs(slug):
    """FAQ items (question, answer) for a service slug (French slug), or the generic ones."""
    return SERVICE_FAQS.get(slug) or SERVICE_FAQS['_default']
