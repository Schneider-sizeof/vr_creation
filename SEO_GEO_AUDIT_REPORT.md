# Rapport d'audit et d'optimisation SEO, GEO et performance — vrcreationcompany.com

- Branche : `claude/friendly-ride-uvv6yl`
- Point de départ : commit `2119899` (`main`). Un tag de sauvegarde local, `backup/pre-seo-geo-audit-20261216`, a été créé sur ce commit.
- **Code de production** : la production ne tourne pas sur `main` mais sur la branche **`seo-overhaul`** (commit `de9933c`, 9 commits de plus que `main` : pages villes « Zones d'intervention », enrichissement des pages services, témoignages et logos clients, durcissement HTTPS et redirections). Cette branche a été **fusionnée** dans la branche de travail (commit `ffa6802`) : déployer cette branche conserve toutes les fonctionnalités de production (voir §3, phase 6).
- Date : 16/12/2026
- Statut : **rien n'a été déployé en production.** Le déploiement attend votre validation (voir §12).

> **Limite de l'environnement d'audit, à lire en premier.** La base de données et les médias de production ne sont pas dans le dépôt. Plusieurs CDN (cdn.tailwindcss.com, cdnjs, googletagmanager, flagcdn, unsplash) et le CRM (`crm.vrcreationcompany.com`) n'étaient pas joignables depuis l'environnement de travail. Le site de production (`vrcreationcompany.com`) est devenu joignable en cours de mission, **en lecture seule** : son sitemap (114 URL) et ses pages ont été crawlés, sans aucune écriture (aucun formulaire envoyé).
> Par conséquent :
> - Tout a été développé et testé **localement**, sur une base reconstruite **comme en production** : migrations et commandes de données de la branche `seo-overhaul` (`load_demo_data`, `seed_northern_cities`, `seed_seo`), **puis** les migrations de cette branche par-dessus. Les médias sont **synthétiques**, de même poids que ceux de l'audit (image hero de 4,46 Mio, vidéo de 12,6 Mio).
> - Les scores PageSpeed « avant » n'ont pas pu être mesurés (outil externe non joignable). Les chiffres « avant » ci-dessous sont des poids de fichiers connus et des constats faits sur le HTML de production, pas des scores.
> - Les scores « après » sont des mesures Lighthouse **locales** : production simulée (Gunicorn + WhiteNoise + gzip émulant le `mod_deflate` d'Apache). Ils doivent être **reconfirmés sur PageSpeed Insights après déploiement**.

---

## 1. Diagnostic initial (commit 2119899, et production crawlée)

**Constats faits sur la production elle-même** (HTML servi par `vrcreationcompany.com`, branche `seo-overhaul`) :
- Le sitemap annonce **114 URL**, qui répondent toutes 200 : 30 pages « zones d'intervention » (hub + 9 villes × 3 langues), 24 pages services (8 services), réalisations, études de cas, blog (3 articles), promotions et pages fixes.
- Les **3 liens `/fr/etudes-de-cas/…`** de l'audit répondent bien **404** en production.
- Le **bug hreflang** est confirmé en production : la page FR de Villa Méditerranée déclare `ar-MA → /ar/realisations/villa-mediterranee/` (URL inexistante), et la page AR pointe vers `/fr/realisations/fyl-…/`.
- La production charge toujours **Tailwind par le CDN** (compilation dans le navigateur).
- Les titres servis en production sont **corrects (pas de mojibake)** : le mojibake venait du fichier `seed_seo.py` du dépôt et n'apparaissait qu'avec une base reconstruite depuis ce fichier. La migration de réparation est donc sans effet en production (voir §2-18).
- Le numéro +212 660 78 50 38 n'apparaît en production que dans un **commentaire HTML** `TODO_OWNER`, pas dans le contenu visible.
- La production charge un **widget CRM absent de toutes les branches git** : `<script src="https://crm.vrcreationcompany.com/api/widget.js" data-key="…" data-mode="connect" defer>`, inséré entre `</head>` et `<body>`, donc ajouté directement sur le serveur. Il a été intégré au code (voir §2-47).

**Constats sur le code du commit 2119899** :

| Domaine | Constat |
|---|---|
| Rendu CSS | Tailwind chargé **à l'exécution** via `cdn.tailwindcss.com` : un script d'environ 400 Ko qui compile le CSS dans le navigateur et bloque le rendu. La configuration était écrite en ligne dans `base.html`. |
| Icônes | Feuille Font Awesome 6.4.0 **complète** chargée depuis cdnjs : `all.min.css` de 102 Ko, plus les polices solid (150 Ko), brands (108 Ko) et regular (25 Ko), pour environ 170 icônes réellement utilisées. |
| Polices | Google Fonts : deux origines tierces sur le chemin critique, et transfert de l'adresse IP des visiteurs à Google. |
| Drapeaux | Images servies par `flagcdn.com`, une origine tierce de plus. |
| Hero | Image JPEG d'origine (environ 4,1 Mio) servie telle quelle, **plus** une vidéo MP4 (environ 11,4 Mio) qui démarrait en même temps, y compris sur mobile. |
| Images | Pas de `srcset`, ni de WebP, ni de `width`/`height` sur la plupart des `<img>`. Plusieurs `src=""` vides (lightbox). Des images de repli venaient d'Unsplash. Des images statiques référencées étaient absentes. |
| Médias Django | La vue `django.views.static.serve` ne gère pas les requêtes **Range** : la lecture MP4 échoue ou est dégradée sur Safari et iOS. Aucun en-tête `Cache-Control`. |
| Cache | `.htaccess` mettait en cache pour **1 an** des CSS/JS **non versionnés**, donc des visiteurs pouvaient garder d'anciennes versions. |
| hreflang | Construit par **simple substitution du préfixe de langue**. Les slugs traduits étaient ignorés : par exemple, la page AR de Villa Méditerranée (`fyl-lbhr-…`) pointait vers une URL inexistante. Aucune réciprocité, aucun `x-default`. |
| Liens cassés | 3 liens `/fr/etudes-de-cas/{residence-azure,villa-mediterranee,concept-store-lumiere}/` dans le contenu des services, qui renvoyaient des 404 (ce sont des « réalisations », pas des études de cas). |
| 404 | La page 404 n'était pas `noindex` et affichait des hreflang. |
| Titres et meta | **Encodage cassé (mojibake)** dans tous les titres et descriptions gérés par `PageSEO`, par exemple « ModÃ©lisation 3D… Ã  Tanger » ou « Ù†Ù…Ø°Ø¬Ø©… » en arabe. Cause : le fichier `seed_seo.py` avait été enregistré doublement encodé. Les pages services EN/AR affichaient un `<title>` et une description **en français**. |
| JSON-LD | `priceRange: "$$"` non justifié. Des URL de réseaux sociaux **inventées** servaient de valeur de repli dans `sameAs`. Les coordonnées GPS du JSON-LD (35.7772, -5.8047) contredisaient la carte intégrée (35.7595, -5.834). Pas d'`@id` stable. |
| GTM et consentement | GTM était chargé **sans** l'événement `gtm.js` (le conteneur ne déclenchait probablement aucune balise sur page vue) et **avant tout consentement**. Les cases « analytics » et « marketing » de la bannière étaient **pré-cochées**. Le texte de la bannière disait « en poursuivant votre navigation, vous acceptez », ce qui n'est pas conforme. |
| Blog | Le contenu Markdown (produit par le générateur Gemini) était rendu brut avec `|safe` : mise en forme cassée et risque XSS. Le temps de lecture était figé après le premier enregistrement. Les articles similaires étaient calculés mais jamais affichés. Pas d'auteur structuré. Le blog n'apparaissait ni dans le menu ni dans le pied de page. |
| Blog (bug de données) | La migration 0002 avait ajouté `status='draft'` par défaut à des articles **déjà publiés**. Le premier enregistrement dans l'admin les **dépubliait sans prévenir**. |
| Secteurs, GEO | Aucune page sectorielle. Aucune page géographique, ce qui est une bonne chose : pas de pages minces dupliquées. |
| CRM | Aucun CRM externe dans le dépôt (le widget `crm.vrcreationcompany.com` existe seulement sur le serveur de production, voir plus haut). Les leads sont enregistrés dans `ContactSubmission` (admin Django). Aucune attribution des leads (source, UTM, page d'origine). Aucun événement `generate_lead`. |
| Tests | 5 des 12 tests existants échouaient : le middleware de domaine canonique rejetait `testserver`. |

---

## 2. Anomalies détectées (liste exhaustive) et statut

✅ = corrigé · ⚠️ = signalé, nécessite une validation humaine · ℹ️ = constat sans action

1. ✅ Tailwind via CDN, qui bloquait le rendu.
2. ✅ Font Awesome complet → sous-ensemble de 178 icônes.
3. ✅ Google Fonts → polices auto-hébergées (variables, sous-ensembles latin et latin-ext).
4. ✅ Drapeaux flagcdn → SVG locaux.
5. ✅ Image hero de 4 Mio → variantes WebP de 480, 800, 1200 et 1920 px, `srcset`/`sizes`, `fetchpriority="high"` et préchargement (preload).
6. ✅ Vidéo hero : plus aucun chargement sur mobile, ni avec `prefers-reduced-motion`, ni en mode Save-Data ou en 2G/3G. Sur desktop, elle n'est chargée qu'**après** l'événement `load` et une période d'inactivité. L'image et la vidéo ne se chargent plus en même temps.
7. ✅ `<img>` sans dimensions (CLS) : dimensions automatiques depuis les manifestes WebP et pour les images `/static/`.
8. ✅ `src=""` vides (lightbox) supprimés.
9. ✅ Images de repli Unsplash → images locales.
10. ✅ Images statiques manquantes (`*.webp` dans strategic et promotions).
11. ✅ Pas d'optimisation des images envoyées depuis l'admin → génération automatique des variantes WebP à l'enregistrement (signal `post_save`).
12. ✅ Pas de support Range pour les MP4 → nouvelle vue `serve_media` (réponses 206/416, `Cache-Control` de 30 jours).
13. ✅ Cache d'un an sur des CSS/JS non versionnés → noms de fichiers hachés (`CompressedManifestStaticFilesStorage`), cache `immutable` uniquement sur les fichiers hachés, `.br`/`.gz` précompressés.
14. ✅ hreflang par substitution de préfixe → hreflang construit à partir des **objets traduits réels** : réciproques, `fr-MA` / `en` / `ar-MA` / `x-default`, limités aux langues réellement rédigées.
15. ✅ Slug d'une autre langue (ex. `/fr/realisations/<slug-ar>/`) → redirection 301 vers le slug canonique de la langue.
16. ✅ 3 liens cassés `/etudes-de-cas/…` : contenu corrigé (migration `services/0006`) **et** redirection 301 `/xx/etudes-de-cas/<slug>/` → `/xx/realisations/<slug>/` lorsqu'il s'agit d'un projet.
17. ✅ Page 404 : vrai statut 404, `noindex`, sans hreflang.
18. ✅ Mojibake dans `PageSEO` : fichier `seed_seo.py` réparé, et **migration `seo/0003` qui répare la base en place**. Elle ne modifie que les valeurs qui se décodent proprement. En production, les titres sont déjà corrects : la migration n'y changera rien.
19. ✅ `<title>` et description en français sur les pages EN/AR → on utilise désormais la valeur de la langue courante, sans retomber sur le français. Meta EN/AR des 6 services ajoutées (migration `services/0007`, qui ne remplit que les champs vides).
20. ✅ Sitemap : `x-default`, langues filtrées par article ou page, aucune page `noindex` (les pages légales `noindex` ont été retirées), aucun brouillon.
21. ✅ robots.txt : `Allow` sur `/static/` et `/media/` (ressources nécessaires au rendu), `Disallow` limité à l'admin et à `/i18n/`.
22. ✅ JSON-LD : un `@graph` unique, `@id` stables `#organization` et `#website`. Retrait de `priceRange` et des `sameAs` inventés. `geo` émis uniquement s'il est renseigné. `BlogPosting`, `Service`, `CreativeWork`, `FAQPage`, `BreadcrumbList` ajoutés. `VideoObject` émis uniquement si toutes les données existent.
23. ✅ GTM : amorçage standard (`gtm.js`), différé après le chargement ou à la première interaction. Consent Mode v2 **refusé par défaut**.
24. ✅ Cases de la bannière cookies pré-cochées → décochées.
25. ✅ Lien « En savoir plus » de la bannière, jugé non descriptif par Lighthouse → « Notre politique de cookies ».
26. ✅ Ordre des titres dans le pied de page (`h4` sans `h2`) → `h2`, avec un rendu visuel identique.
27. ✅ Blog : Markdown converti de façon sûre (`markdown` + `nh3`), temps de lecture recalculé, articles similaires affichés, catégories, fiches auteurs, services liés, CTA, `BlogPosting`.
28. ✅ Bug de dépublication silencieuse des articles → migration `blog/0007`, qui aligne `status` sur la visibilité actuelle sans changer aucune visibilité.
29. ✅ Articles non traduits servis en EN/AR avec le contenu français → `noindex` sur ces versions, et absents du sitemap et des hreflang.
30. ✅ Téléphone et WhatsApp codés en dur dans les gabarits → lus depuis `SiteSettings` (pied de page, contact, page service, bouton flottant).
31. ✅ Lien du CTA hero `/contact/` (sans préfixe de langue, donc une 301) → URL localisée (filtre `localize_url`).
32. ✅ Tests cassés par le middleware d'hôte → réglage `CANONICAL_DOMAIN_REDIRECT_ENABLED` (désactivé en dev et en test).
33. ✅ L'icône `fa-calendar-star` n'existe qu'en version Pro, donc invisible → alias vers `fa-calendar-check`.
34. ⚠️ **Téléphone incohérent** : +212 625 07 14 98 sur le site, contre +212 660 78 50 38 dans des annuaires. **Rien n'a été modifié.** À trancher (voir §9).
35. ⚠️ **Coordonnées GPS contradictoires** : JSON-LD 35.7772, -5.8047 contre carte 35.7595, -5.834. Les champs `latitude`/`longitude` ont été laissés **vides** et `geo` n'est pas émis. À renseigner depuis la fiche Google Business Profile.
36. ⚠️ **Prix affichés** dans le contenu des services, par exemple « À partir de 3 200 MAD HT », « 5 500 MAD HT », « 4 800 MAD HT », « 2 500 MAD HT » (venant de `sync_seo_audit`) : **aucune modification**, car c'est un engagement commercial. À confirmer.
37. ⚠️ **Résultats commerciaux non sourcés** : « taux de vente anticipée de 60 % » (Résidence Azure, contenu des services) ; « nos données montrent… réduction du cycle de vente de 30 à 50 % » et « ROI en semaines » (article « 5 raisons… », **présent en production** : `/fr/blog/5-raisons-visite-virtuelle-immobilier/` ; le texte de production n'a pas pu être relu ici) ; texte de la page Études de cas, « ont boosté les ventes ». **Rien n'a été supprimé.** Une case « Résultats vérifiés » et un champ « Source » ont été ajoutés aux projets pour le contrôle éditorial.
38. ⚠️ **Contraste des boutons `btn-primary`** (blanc sur `#3d8eb9`, environ 3,6:1, sous le seuil de 4,5:1 pour du petit texte) : principale cause du score accessibilité de 96. Corriger demanderait de modifier la charte graphique, donc **rien n'a été fait**. Il faut une décision design, par exemple un bleu plus foncé réservé aux boutons.
39. ⚠️ **Script de « protection du contenu »** (`main.js` : clic droit, copie et F12 désactivés) : conservé. Il nuit à l'accessibilité, à la citation par les IA (GEO) et à l'expérience utilisateur, sans réellement protéger les images. Suppression recommandée, à valider.
40. ⚠️ **Double comptage possible GA4** : `cookies.js` peut charger GA en direct alors que GTM contient sans doute une balise GA4. À vérifier dans le conteneur GTM `GTM-5XMMF7G5`.
41. ⚠️ Texte de la bannière cookies « En poursuivant votre navigation… vous acceptez » : non conforme (le consentement doit être un acte positif). Le wording juridique n'a pas été réécrit. À valider par vous ou par votre conseil.
42. ⚠️ Auteur de démonstration « Alexandre Moreau » (dans `load_demo_data`) : vérifier qu'aucun auteur fictif n'est affiché en production.
43. ℹ️ Les segments d'URL EN/AR sont identiques aux segments FR (`/en/realisations/`…). **Rien n'a été modifié** : changer les URL exigerait une stratégie de redirection complète, pour un gain SEO marginal.
44. ℹ️ Classes `prose` sans le plugin typography (pages légales, projets) : sans effet, mais inchangées pour préserver le rendu actuel. Le blog utilise un style dédié, `.article-body`.
45. ℹ️ Classe `text-xxs` non définie (déjà présente avant). Le rendu reste inchangé.
46. ℹ️ **Pages géographiques** : la production possède déjà, via `seo-overhaul`, un hub « Zones d'intervention » et 9 pages villes (Tanger, Tétouan, Asilah, Larache, Chefchaouen, Al Hoceima, M'diq, Martil, Fnideq), en 3 langues. Elles ont été **conservées**. Le contenu est propre à chaque ville (contexte local, quartiers, logistique, FAQ), donc ce ne sont pas des pages minces dupliquées. Aucune nouvelle page ville n'a été créée, et aucune ne déclare d'agence ou d'adresse locale : les données structurées décrivent un service rendu **depuis le bureau de Tanger** (voir 49).
47. ✅ **Widget CRM** de production (absent de git) intégré au code : réglages `CRM_WIDGET_ENABLED`, `CRM_WIDGET_SRC`, `CRM_WIDGET_KEY` et `CRM_WIDGET_MODE` (valeurs par défaut identiques à la production : même URL, même clé publique, mode `connect`). Le script est chargé en `defer` avant `</body>`. Sans cela, un déploiement depuis git aurait **supprimé** le widget. Il est chargé sans attendre le consentement, comme aujourd'hui en production : **décision du 16/12/2026, conserver ce fonctionnement** (voir §9).
48. ✅ **Sitemap** : les alternates utilisaient `hreflang="fr"`/`"ar"`, alors que les pages déclarent `fr-MA`/`ar-MA`. Le `x-default` pointait vers une URL sans préfixe (`/zones-intervention/…`), qui n'est qu'une redirection. Les deux sont maintenant identiques aux balises des pages (`x-default` → version `/fr/`). Le défaut existe aussi en production.
49. ✅ **Pages villes** : WhatsApp codé en dur → numéro des Paramètres du site. Les CTA « devis » portent l'attribution (`?page=zone-<ville>`) et l'événement `request_quote`. Le JSON-LD ville est un `Service` dont le `provider` est l'entité unique (`#organization`), sans fausse agence locale. L'image de fond du hero, élément LCP en mobile, passe d'un JPEG de 223 Ko en CSS à un WebP responsive (LCP 3,0 s → 2,3–2,4 s). Ordre des titres corrigé, pastilles « #01 » de nouveau lisibles. Des **scénarios types** étaient présentés comme des projets réalisés (« Projets types réalisés à … », « Exemples récents de missions menées », « Livrables validés ») : reformulés en « Projets types à … », « Exemples de missions que nous pouvons mener », « Scénario type ».
50. ✅ **Pages services enrichies** (catalogue de `seo-overhaul`) : la recherche des données se faisait avec le slug de la langue courante, donc l'enrichissement aurait disparu en EN/AR dès qu'un slug traduit diffère. Elle utilise maintenant le slug FR, stable. FAQ du catalogue par langue, avec repli sur les FAQ génériques. Les cartes « réalisations associées » affichaient « Tanger, Maroc » pour tous les projets : elles affichent maintenant le champ `location` du projet, s'il est rempli.
51. ✅ **JSON-LD** : `seo-overhaul` ajoutait un second nœud `WebSite` et une `LocalBusiness` avec horaires par défaut (« TODO_OWNER: verify… »), téléphone et adresse en dur. Un seul graphe est conservé (`#organization` + `#website`), alimenté par les Paramètres du site. Les **horaires d'ouverture non vérifiés ne sont pas émis**.
52. ✅ **Témoignages** (modèle ajouté par `seo-overhaul`) : le bloc affichait toujours 5 étoiles, quelle que soit la note saisie. Il affiche désormais la note enregistrée. Aucun balisage `Review` ou `AggregateRating` n'est émis. Aucun témoignage n'existe dans le code : ils ne s'affichent que s'ils sont saisis dans l'admin.
53. ⚠️ **Affirmations à vérifier sur les pages villes et le hub** (contenu de production, **non modifié** car ce sont des engagements commerciaux ou des affirmations techniques) : « Télépilotes drone certifiés DCAA », « Scanners 360° LiDAR & HDR », « interventions rapides sous 24 à 48 heures », « Devis gratuit sous 24 heures », « proposition technique chiffrée sous 24h », « Bureaux ouverts du lundi au vendredi », « catalogue complet de nos 7 services » (8 services en production, 6 dans la base de démonstration). L'adresse du hub est écrite en dur dans le texte.
54. ⚠️ **Articles de blog de production** (3) : après déploiement, une version EN ou AR **sans titre ou contenu traduit** passera en `noindex` et sortira du sitemap. C'est voulu (pas de contenu français servi comme anglais), mais le nombre d'URL du sitemap baissera d'autant.

---

## 3. Corrections implémentées (par phase)

### Phase 0 — Socle
- `apps/seo/middleware.py` + `config/settings/dev.py` : `CANONICAL_DOMAIN_REDIRECT_ENABLED`.
- Fallback de la page d'accueil (`apps/core/views.py`) aligné sur la migration 0016. Pages 404 et 500 : `noindex`.

### Phase 1 — Performance
- **CSS compilé** : `frontend/` (Tailwind 3.4.17, configuration reprise à l'identique de l'ancienne config en ligne, safelist des classes ajoutées par JS). Le script `npm run build` produit **un seul fichier**, `static/css/site.min.css` (Tailwind + `main.css` minifié, même ordre de cascade qu'avant) : **13 Ko en Brotli**.
- **Font Awesome** : commande `python manage.py build_icons`, qui recense les icônes des gabarits, du JS, du Python et de la base, puis génère `static/vendor/fontawesome/` : CSS de 3 Ko en Brotli, polices solid 14,7 Ko, regular 5,5 Ko, brands 2 Ko. Le chargement ne bloque pas le rendu.
- **Polices** auto-hébergées : `static/vendor/fonts/` (Inter et Playfair Display variables, OFL), `font-display: swap`.
- **Images** : `apps/core/images.py` (variantes WebP 480/800/1200/1920, qualité 80, sans agrandissement, originaux conservés, manifeste JSON), gabarits `{% responsive_image %}` et `{% image_preload %}`, filtre `image_variant`, signal `post_save` (`IMAGE_AUTO_OPTIMIZE`), commande `optimize_media [--force] [--report]`.
- **Vidéo hero** : commande `optimize_hero_video [--apply] [--poster]` (H.264 720p, CRF 28, sans piste audio, `faststart`). L'original est conservé.
- **Médias** : `apps/core/media_views.py` (Range, 206/416, `Cache-Control`, protection contre la traversée de chemin).
- **Visites 360°** : `static/js/tour-loader.js`. Pannellum n'est chargé que lorsque le viewer approche de l'écran (IntersectionObserver), et les iframes de visite n'apparaissent qu'au clic.
- **GTM et consentement** : Consent Mode v2 (refusé par défaut, restauré depuis le cookie), GTM différé, événement `consent_update`.
- **Cache** : `.htaccess` (Brotli, ld+json compressé, `immutable` uniquement sur les fichiers hachés, MP4 en cache 30 jours avec `Accept-Ranges`, HTML en `no-cache`).
- `main.js` : écouteurs de défilement passifs, effet *tilt* limité aux pointeurs fins et désactivé avec `reduced-motion`.

### Phase 2 — SEO technique
- `apps/seo/i18n.py` : URL par objet et par langue, alternates réciproques, `canonical_redirect` (301), `localize_path`, `localize_links` (réécriture à l'affichage des liens internes du contenu vers la langue de la page).
- `apps/seo/templatetags/seo_tags.py` réécrit : meta (attributs échappés, canonical auto-référent, robots), hreflang, JSON-LD (voir §2-22), filtres `localize_internal_links` et `localize_url`.
- `apps/seo/sitemaps.py` : `x_default`, filtrage par langue, `PageSEO.no_index` respecté, sitemap des secteurs.
- `templates/seo/robots.txt`.
- Migrations : `services/0005` (liens cassés), `seo/0003` (mojibake), `services/0006` (meta EN/AR).
- H1 des pages de liste rendus descriptifs (Services, Réalisations, Études de cas, Blog), traduits en EN/AR.

### Phase 3 — Blog
- `apps/blog/rendering.py` : Markdown → HTML assaini par nh3 (liste blanche, `rel="noopener noreferrer"`, `<h1>` rétrogradés en `<h2>`, images en `lazy`).
- Modèle `Author` (nom, fonction, bio traduite, photo, profil) ; champs `author_profile`, `related_services` et `word_count` sur `Article` ; `is_available_in(lang)` ; `get_related()`.
- Gabarits : métadonnées (date, mise à jour, auteur, temps de lecture), encart auteur, services liés, CTA, « À lire aussi », filtres de catégories. Liens Blog dans le menu desktop, le menu mobile et le pied de page (3 langues).
- **12 briefs éditoriaux en BROUILLON** (migration `blog/0005`), sans aucun prix, chiffre ni client. Chacun contient la requête cible, l'intention, un plan, les informations à fournir et les services liés. **Ils ne sont jamais publiés automatiquement.**
- Migrations `blog/0003` (schéma), `0004` (recalcul du temps de lecture) et `0006` (correctif de statut).

### Phase 4 — Secteurs, portfolio, CRM, analytics
- **Nouvelle app `apps/sectors`**, administrable et multilingue (modeltranslation) : proposition de valeur, problèmes, services, bénéfices, livrables, contenu, projets réels (manuels et/ou par secteur du portfolio), FAQ (inline), CTA contact (secteur prérempli) et WhatsApp, image, meta.
  - **7 pages créées en brouillon** (migration `sectors/0002`) : promoteurs-immobiliers, architectes, hotels-tourisme, evenementiel, showrooms-commerces, industrie, collectivites-patrimoine. Contenu FR et EN **sans aucun chiffre, client ni prix**. L'arabe reste vide, donc ces pages ne seront pas publiées en AR tant qu'une traduction n'aura pas été faite.
  - Un brouillon (ou une page non traduite) renvoie 404 au public. L'aperçu est réservé au staff, en `noindex`. La page liste renvoie 404 tant qu'aucune page n'est publiée. Le lien du pied de page n'apparaît qu'à la première publication.
- **Portfolio** (migration `portfolio/0002`) : `location` (traduite), `services` (M2M, avec liens vers les pages services), `tools_used`, `results_verified`, `results_source`.
- **Attribution des leads** (migration `contact/0002`) : `service_interest`, `sector_page`, `language`, `source_page`, `landing_page`, `referrer`, `utm_*`, plus le canal calculé dans l'admin (« Origine du lead », filtres par langue et UTM).
  - Côté serveur, sans cookie : paramètres d'URL (`?service=`, `?secteur=`, `?page=`, `utm_*`) et page d'origine interne (Referer).
  - Côté navigateur, **uniquement avec le consentement analytics** : première page de la visite, référent externe et UTM, conservés en `sessionStorage` (limité à l'onglet) et recopiés dans des champs cachés.
  - Les valeurs trop longues sont tronquées : un lead n'est jamais rejeté pour ce motif.
- **Événements dataLayer** (`static/js/tracking.js`) : `click_whatsapp`, `click_phone`, `click_email`, `request_quote`, `start_virtual_tour`, `view_portfolio`, `generate_lead`. Le dernier n'est émis **qu'une fois**, sur la page de confirmation, après un enregistrement réel, à partir d'un indicateur de session à usage unique. **Aucune donnée personnelle** n'est envoyée (ni nom, ni e-mail, ni téléphone, ni message), ce que vérifient les tests.

### Phase 6 — Fusion du code de production (`seo-overhaul`)
- Fusion de `origin/seo-overhaul` (commit de fusion `ffa6802`). Les 25 fichiers en conflit (dont 6 fichiers de traduction) ont été résolus un par un : les fonctionnalités de production (pages villes, catalogue des services, témoignages, logos clients, redirections, en-têtes HTTPS, traductions) sont conservées, et les corrections SEO, performance et suivi de cette branche sont réappliquées par-dessus.
- **Migrations renumérotées** après celles de la production (`services/0005_city`, `core/0020_clientlogo…`, `blog/0003_article_meta…`) : `services/0006` et `0007`, `core/0021`, `blog/0004` à `0007`. Vérifié sur une base créée et alimentée avec le code de `seo-overhaul`, puis migrée avec cette branche : les 12 migrations s'appliquent sans erreur et `makemigrations --check` ne signale rien.
- Traductions : union des deux catalogues (3 libellés différaient ; la version de production a été gardée), plus les nouveaux libellés, en FR/EN/AR.
- CSS Tailwind et sous-ensemble d'icônes recompilés pour les classes et icônes des pages villes.
- Widget CRM, sitemap, pages villes, services, témoignages : voir §2, points 47 à 52.

---

## 4. Fichiers modifiés et créés

**Nouveaux** : `apps/sectors/*` (app, migrations, admin, vues, urls, tests) · `apps/seo/{i18n.py,text_repair.py,tests.py}` · `apps/seo/migrations/0003_*` · `apps/core/{images.py,signals.py,media_views.py}` · `apps/core/templatetags/{media_tags.py,site_tags.py}` · `apps/core/management/commands/{build_icons,optimize_media,optimize_hero_video}.py` · `apps/core/migrations/0021_*` · `apps/blog/{rendering.py,templatetags/blog_tags.py}` · `apps/blog/migrations/0004…0007` · `apps/contact/{tests.py,migrations/0002_*}` · `apps/portfolio/migrations/0002_*` · `apps/services/{faq.py,migrations/0006_*,0007_*}` · `static/img/strategic/projet-immobilier-640w.webp` · `frontend/*` (outillage de build, sans `node_modules`) · `static/css/site.min.css` · `static/js/{tracking.js,tour-loader.js}` · `static/vendor/{fontawesome,fonts}/` · `static/img/flags/*.svg` · `static/img/{strategic,promotions}/*.webp` · `templates/sectors/*` · ce rapport.

**Modifiés** : `.htaccess`, `.gitignore`, `requirements.txt` (`Markdown`, `nh3`), `config/settings/{base,dev,prod}.py`, `config/urls.py`, `locale/{fr,en,ar}/LC_MESSAGES/django.{po,mo}` (913 messages après fusion, **aucune traduction existante modifiée**), `apps/{blog,contact,core,portfolio,seo,services}/…` (modèles, vues, admin, traduction, sitemaps, gabarits de balises), `static/js/{main,cookies}.js`, ainsi que les gabarits `base`, `partials/{header,footer,page_hero,cookie_banner}`, `core/*`, `services/*` (dont `city_hub` et `city_detail`), `portfolio/*`, `blog/*` et `contact/*`.

**Venus de `seo-overhaul`** (fusionnés, non écrits dans cette mission) : `apps/services/{service_catalog_data.py,management/commands/seed_northern_cities.py,migrations/0005_city.py}`, `apps/core/migrations/0020_clientlogo…`, `apps/blog/migrations/0003_article_meta…`, `templates/services/city_{hub,detail}.html`, `scripts/*`, `SEO_CHANGES.md`.

---

## 5. Nouvelles pages et fonctionnalités

| Élément | URL / accès | État |
|---|---|---|
| Zones d'intervention (hub + 9 villes) | `/fr/zones-intervention/`, `/fr/zones-intervention/<ville>/` (FR/EN/AR) | Existant en production, conservé et corrigé (§2-49) |
| Widget CRM | toutes les pages | Actif, réglable par `CRM_WIDGET_*` |
| Hub Secteurs | `/fr/secteurs/`, `/en/secteurs/` | 404 tant qu'aucune page n'est publiée |
| 7 pages secteurs | `/fr/secteurs/<slug>/` | **Brouillons** : à relire puis passer en « Publié » dans l'admin (Secteurs → Pages secteurs) |
| 12 briefs de blog | Admin → Blog → Articles | **Brouillons**, à rédiger et valider |
| Fiches auteurs | Admin → Blog → Auteurs | À créer (personnes réelles uniquement) |
| Attribution des leads | Admin → Messages de contact → « Origine du lead » | Actif |
| Événements GA4 | dataLayer | Actif ; balises GTM à créer (§10) |
| Optimisation d'images | automatique à l'envoi ; `manage.py optimize_media` pour l'existant | Actif |

---

## 6. Performance : avant / après

### Poids des ressources critiques

| Ressource | Avant (2119899) | Après |
|---|---|---|
| CSS | script Tailwind CDN (environ 400 Ko de JS, compilation dans le navigateur) + `main.css` de 42 Ko non minifié | `site.min.css` : **13 Ko en Brotli**, 1 requête |
| Icônes | `all.min.css` 102 Ko + polices 150 + 108 + 25 Ko (cdnjs) | CSS 3 Ko (Brotli) + polices **22 Ko** au total |
| Polices de texte | Google Fonts (2 origines tierces) | auto-hébergées (Inter latin 48 Ko), même origine |
| Image hero (LCP) | JPEG d'environ 4,1 Mio pour tous les écrans | WebP de 480 à 1920 px selon l'écran (la taille réelle dépend de la photo de production) |
| Vidéo hero | environ 11,4 Mio dès le chargement, mobile compris | **0 sur mobile** ; desktop : après `load` + inactivité ; version 720p via la commande dédiée |
| Origines tierces sur le chemin critique | cdn.tailwindcss.com, cdnjs, fonts.googleapis, fonts.gstatic, flagcdn | **aucune** (GTM différé après `load`) |

### Lighthouse 12 « après », mesuré localement

Conditions : production simulée, Lighthouse mobile par défaut (Moto G Power, 4G lente simulée) ou preset desktop, médias **synthétiques**. Le score « Bonnes pratiques » (75-76) est **pénalisé par le test en HTTP local** (`is-on-https`, `redirects-http`) et par les erreurs console de GTM et du widget CRM, bloqués dans l'environnement de test : ce ne sont pas des défauts du site.

**Après fusion avec le code de production** (base reconstruite comme en production, mêmes médias synthétiques) :

| Page | Mobile Perf | Mobile LCP | CLS | Desktop Perf | Desktop LCP | SEO | Access. |
|---|---|---|---|---|---|---|---|
| `/fr/` (accueil) | 93–95 (2 passages) | 2,9–3,2 s | ≤ 0,005 | 99 | 0,8 s | **100** | 96 |
| `/fr/zones-intervention/` | 99 | 1,7 s | 0,009 | — | — | **100** | 95 |
| `/en/zones-intervention/` | 100 | 1,7 s | 0,005 | — | — | **100** | 95 |
| `/fr/zones-intervention/tetouan/` | 97–98 (avant correction : 94, LCP 3,0 s) | 2,3–2,4 s | ≤ 0,009 | 100 | 0,5 s | **100** | 95 (avant : 93) |
| `/ar/zones-intervention/chefchaouen/` | 98 | 2,3 s | 0,006 | — | — | **100** | 93 (mesuré avant la correction des titres) |
| `/fr/services/visites-virtuelles/` | 97–98 | 2,3–2,4 s | ≤ 0,009 | — | — | **100** | 95 |
| `/en/realisations/villa-mediterranee/` | 99 | 2,0 s | 0,009 | — | — | **100** | 95 |
| `/ar/blog/` | 99 | 1,7 s | 0,009 | — | — | **100** | 100 |

**Avant fusion** (base de démonstration de `main`) :

| Page | Mobile Perf | Mobile LCP | CLS | TBT | Desktop Perf | Desktop LCP | SEO | Access. |
|---|---|---|---|---|---|---|---|---|
| `/fr/` (accueil) | 93–96 (5 passages) | 2,7–3,2 s | 0,006–0,009 | 0–40 ms | 99 | 0,9 s | **100** | 96 |
| `/ar/` | 91–92 | 3,3 s | 0,005 | 0 ms | 99 | 0,8 s | **100** | 96 |
| `/en/` | 93–94 | 3,2 s | 0,006 | 0–20 ms | 99 | 0,9 s | **100** | 96 |
| `/fr/services/modelisation-3d/` | 98 | 2,3 s | 0,009 | 0 ms | 99 | 1,0 s | **100** | 95 |
| `/fr/realisations/villa-mediterranee/` | 99 | 2,0 s | 0,009 | 0 ms | 98 | 1,1 s | **100** | 95 |
| `/fr/blog/<article>/` | 100 | 1,8 s | 0,008 | 30 ms | 100 | 0,7 s | **100** | 95 |
| `/fr/contact/` | 100 | 1,8 s | 0,009 | 0 ms | 100 | 0,7 s | **100** | 94 |

**Objectifs** (mobile ≥ 90, SEO 100, LCP ≤ 2,5 s, CLS < 0,1) :
- SEO 100 : **atteint** sur toutes les pages mesurées.
- CLS < 0,1 : **atteint** partout (≤ 0,009).
- Performance mobile ≥ 90 : **atteint** sur toutes les pages mesurées, localement.
- LCP ≤ 2,5 s : **atteint sur les pages intérieures**, **non atteint localement sur les pages d'accueil** (2,7 à 3,3 s en mobile). Cause identifiée : les 6 images des cartes « services » (chargement différé, mais récupérées tôt par Chrome mobile) se partagent la bande passante simulée avec l'image hero. Or les images synthétiques utilisées (bruit numérique, quasi incompressible, environ 83 Ko chacune en 800 px) sont plus lourdes que de vraies photos. **À vérifier sur PageSpeed Insights avec les vraies images.** Si le LCP reste au-dessus de 2,5 s : réduire le nombre de cartes visibles sous le hero sur mobile, ou passer ces cartes en 640 px.
- Après fusion, le constat est le même : accueil mobile à 2,9–3,2 s. Le temps réellement observé est d'environ 0,3 s ; l'écart vient de la simulation de bande passante (6 × 83 Ko d'images de cartes demandées en même temps que le hero). Corriger demande un arbitrage de design : cartes en 480 px (moins nettes sur écran haute densité), ou chargement des cartes après le hero.
- Mesure « avant » : pas de score PageSpeed (outil externe non joignable). La production charge encore Tailwind par CDN, Font Awesome complet, Google Fonts et flagcdn (constaté dans son HTML).

---

## 7. Résultats des tests

- **Tests automatisés : 45/45 OK** (`python manage.py test`), dont 12 existants (5 étaient cassés avant) et **33 nouveaux** :
  - Fusion avec la production : pages villes (canonical, hreflang FR/EN/AR, titre dans la langue, `provider` = entité unique), pages villes dans le sitemap avec des alternates identiques aux pages, un seul nœud `WebSite`, widget CRM présent et désactivable, FAQ et attribution des pages services, étoiles des témoignages fidèles à la note.
  - SEO : hreflang réciproque avec slug arabe, canonicals, 301 de slug, 301 `etudes-de-cas` → `realisations`, vrais 404 `noindex`, robots.txt, sitemap (pas de brouillon, pas de version non traduite, `x-default`), `noindex` des articles non traduits, `<title>` dans la langue de la page, absence de mojibake, réparation de l'encodage.
  - Secteurs : brouillons en 404, aperçu staff en `noindex`, page publiée (FAQPage, hreflang sans AR, secteur prérempli, lien de pied de page, sitemap).
  - Leads : préremplissage, enregistrement de l'attribution, `generate_lead` **une seule fois** et **sans donnée personnelle**, aucun événement sans soumission ni si le formulaire est invalide, troncature.
  - Blog : assainissement XSS, recalcul du temps de lecture, briefs en 404, rendu d'un article publié.
  - Core : aucun CDN bloquant, consentement refusé par défaut, cases décochées, Range 206 et traversée de chemin, `responsive_image`.
- `manage.py check` OK · `makemigrations --check` : aucune migration manquante · `check --deploy` : 3 avertissements liés à la configuration de l'environnement local (voir §9).
- **Crawl local après fusion** (paramètres de production, DEBUG désactivé) : **les 102 URL du sitemap local répondent 200** et **192 liens ou ressources internes** ont été contrôlés. Comparaison avec les **114 URL de production** : les 13 absentes en local viennent des **données**, pas des routes (service `lead-generation`, 3 articles de blog et un slug arabe qui n'existent que dans la base de production). Toutes les routes de production existent dans le code fusionné.
- **Crawl local avant fusion** : 81 URL, toutes en 200, et 200 liens ou ressources contrôlés. Aucun lien cassé, aucune 5xx. Canonical auto-référent partout, hreflang réciproques, une seule `<h1>` par page, aucun `alt` manquant, aucun `src` vide. Seule exception : l'`<img>` de la lightbox, remplie par JS, n'a pas de dimensions.
- **Formulaires** : testés uniquement via le client de test Django, avec l'envoi d'e-mails simulé. **Aucun lead n'a été créé en production.**
- **Captures** (FR/EN/AR, 1280 px, 1024 px et mobile ; pages villes FR desktop et AR mobile après fusion) : design conservé, menu tenant sur une ligne à 1024 px (FR et AR), RTL correct, **aucune erreur JS**.
- **Mode VR et visites** : bouton VR et Pannellum fonctionnels (chargement différé). La logique des visites n'a pas été modifiée.

---

## 8. Anomalies résiduelles

1. LCP mobile de l'accueil entre 2,9 et 3,2 s en local, avant comme après fusion (voir §6). À mesurer en production.
2. Contraste de `btn-primary` (décision de charte, voir §2-38).
3. Vidéo hero : le gain réel de la commande `optimize_hero_video` n'est pas mesurable sur une vidéo synthétique. À lancer sur le vrai fichier.
4. Le crawl de production a été fait (114 URL, voir §1) ; il reste à mesurer les scores PageSpeed avant et après déploiement.
5. Points signalés en §2 (34 à 42, 47, 53 et 54), en attente de validation humaine.
6. L'`<img>` de la lightbox (remplie en JS) reste sans dimensions ; contraste des couleurs de la charte (bleu `#3D8EB9`, gris du thème) sur les nouvelles pages villes.

---

## 9. Actions humaines requises (validation avant ou après déploiement)

1. **Téléphone** : confirmer le numéro officiel (+212 625 07 14 98 ou +212 660 78 50 38), puis aligner **site, Google Business Profile et annuaires** (cohérence NAP). Le numéro se modifie à un seul endroit : Admin → Paramètres du site.
2. **Coordonnées GPS** : renseigner `latitude`/`longitude` dans Paramètres du site, d'après la fiche Google Business Profile.
3. **Prix** « À partir de … MAD HT » dans les pages services : confirmer ou retirer.
4. **Chiffres de résultats** (60 %, 30 à 50 %, ROI) : fournir une source ou reformuler. Cocher « Résultats vérifiés » sur les projets documentés.
5. **Pages secteurs** : relire, ajouter les projets réels et les FAQ, traduire en arabe, puis publier.
6. **Briefs de blog** : rédiger, valider, ajouter les images, puis publier progressivement.
7. **Auteurs** : créer des fiches pour des personnes réelles uniquement, et vérifier l'absence d'auteur fictif.
8. **Bannière cookies** : valider un texte conforme (le consentement doit être un acte positif).
9. **Script anti-copie** : décider de sa suppression.
10. **Contraste des boutons** : décision design.
11. **Réseaux sociaux** : renseigner les URL réelles dans Paramètres du site (elles alimentent `sameAs`).
12. **Widget CRM** : **décision prise (16/12/2026) : il reste chargé comme aujourd'hui, sans attendre le consentement.** Point de vigilance pour votre conseil : si le widget dépose des cookies ou des identifiants de suivi, la réglementation peut exiger un consentement préalable ; le conditionner au consentement resterait un changement simple. Vérifier aussi que la clé `data-key` est bien une clé publique de widget.
13. **Pages villes** : valider ou corriger les affirmations listées en §2-53 (certification drone, LiDAR, délais de 24 à 48 h, devis sous 24 h, horaires, nombre de services).
14. **Témoignages et logos clients** : n'en saisir que de réels, avec l'accord des clients.
15. **Serveur de production** : le widget CRM y a été ajouté hors git. Avant le déploiement, lancer `git status` sur le serveur pour repérer d'autres modifications locales qui seraient écrasées.
16. Production : définir `DJANGO_SECRET_KEY` (clé longue et aléatoire), `SECURE_SSL_REDIRECT=True` si Apache ne force pas déjà HTTPS. Le réglage `X_FRAME_OPTIONS='DENY'` est possible si le site n'est jamais intégré dans une iframe : à vérifier pour les visites.

---

## 10. Actions Google Search Console et Google Analytics

**Search Console**
- Soumettre à nouveau `https://vrcreationcompany.com/sitemap.xml` après le déploiement.
- Demander une indexation (inspection d'URL) pour l'accueil FR/EN/AR, les services, Villa Méditerranée (AR) et le hub « Zones d'intervention ».
- Contrôler dans les rapports « Pages » et « Page avec redirection » les URL `/etudes-de-cas/…`, qui doivent passer en 301.
- Surveiller les rapports Core Web Vitals (données terrain, 28 jours) et Résultats enrichis (FAQ, fil d'Ariane).

**GTM / GA4** (conteneur `GTM-5XMMF7G5`)
- Vérifier qu'une balise de configuration GA4 se déclenche sur *Initialisation – Toutes les pages*, en respectant Consent Mode (les paramètres par défaut sont déjà envoyés par le site).
- Créer des déclencheurs d'événement personnalisé : `generate_lead`, `click_whatsapp`, `click_phone`, `click_email`, `request_quote`, `start_virtual_tour`, `view_portfolio`. Variables de couche de données disponibles : `form_id`, `lead_sector`, `lead_service`, `sector_page`, `language`, `placement`, `tour_name`, `portfolio_item`, `page_language`, `page_type`.
- Marquer `generate_lead` comme **événement clé** (conversion) dans GA4.
- Supprimer le chargement GA en direct de `cookies.js` si le conteneur GTM contient déjà GA4 (sinon il y a double comptage).

**Architecture pour les API GSC / GA4 / PageSpeed (lecture seule) — proposition, non implémentée**
- Un compte de service Google (rôle lecteur sur la propriété GSC et la propriété GA4), avec une clé stockée **hors du dépôt** : variable d'environnement `GOOGLE_APPLICATION_CREDENTIALS` pointant vers un fichier en permissions 600, ou secret cPanel. Clé API PageSpeed dans `PSI_API_KEY`.
- Une commande Django `seo_report` (à créer) qui interrogerait `searchconsole.searchanalytics.query`, `analyticsdata.runReport` et `pagespeedonline.runPagespeed` en lecture seule, puis enregistrerait un instantané (modèle `SeoSnapshot`) consultable dans l'admin, lancé par une tâche cron hebdomadaire. Aucune écriture vers Google ; périmètres OAuth `webmasters.readonly` et `analytics.readonly`.

---

## 11. Prochaines étapes recommandées

1. Déployer en préproduction ou en production après validation, puis lancer PageSpeed Insights (mobile) sur `/fr/`, `/ar/` et une page service.
2. Lancer `optimize_media` et `optimize_hero_video --apply --poster` sur les vrais médias, puis mesurer à nouveau.
3. Publier les secteurs les plus stratégiques (promoteurs, hôtels) avec de vraies réalisations.
4. Rédiger d'abord les 2 articles « prix », qui ciblent une intention transactionnelle, avec les tarifs validés.
5. Créer et alimenter une fiche Google Business Profile cohérente (NAP), avec des photos et une catégorie « Studio de modélisation 3D » ou équivalente.
6. Mettre en place la commande `seo_report` (voir §10).

---

## 12. Déploiement et retour arrière

### Déploiement (cPanel / Passenger), **après validation**
```bash
# 0. Sauvegarde
cp data/db.sqlite3 data/db.sqlite3.bak-$(date +%F) && tar czf media-backup-$(date +%F).tgz media/
# 1. Code — la production est sur seo-overhaul ; cette branche la contient déjà (fusion ffa6802)
git status                                   # repérer les modifications locales du serveur (ex. widget CRM ajouté à la main)
git fetch origin && git checkout claude/friendly-ride-uvv6yl   # ou fusionner cette branche dans seo-overhaul
# 2. Dépendances (ajoutées : Markdown, nh3)
pip install -r requirements.txt
# 3. Migrations (schéma additif + données : liens, mojibake, meta EN/AR, brouillons secteurs/blog, statut blog)
#    Elles s'appliquent après celles déjà présentes en production (services 0005_city, core 0020, blog 0003).
python manage.py showmigrations | grep "\[ \]"   # doit lister les 12 migrations de cette branche
python manage.py migrate
# 4. Traductions et statiques (les CSS/polices compilés sont versionnés : Node n'est PAS requis sur le serveur)
python manage.py compilemessages
python manage.py collectstatic --noinput
# 5. Médias existants
python manage.py optimize_media --report
python manage.py optimize_hero_video --apply --poster      # nécessite ffmpeg ; l'original est conservé
# 6. Redémarrer Passenger
touch tmp/restart.txt
```
Contrôles : `/fr/`, `/ar/realisations/fyl-lbhr-labyd-lmtost-km-khs-fkhr/`, `/fr/etudes-de-cas/residence-azure/` (doit répondre 301), `/fr/zones-intervention/tetouan/`, `/sitemap.xml`, `/robots.txt`, présence du widget CRM dans le HTML, un envoi de test du formulaire, une visite 360°, le mode VR.

Rebuild des CSS (uniquement si des gabarits changent de classes) : `cd frontend && npm ci && npm run build`. Rebuild des icônes : `python manage.py build_icons`.

### Retour arrière
```bash
# Base : restaurer la sauvegarde (le plus sûr)
cp data/db.sqlite3.bak-AAAA-MM-JJ data/db.sqlite3
# ou, sans sauvegarde, défaire les migrations AVANT de changer de code (dans cet ordre) :
python manage.py migrate sectors zero
python manage.py migrate blog 0003_article_meta_description_article_meta_description_ar_and_more
python manage.py migrate contact 0001
python manage.py migrate portfolio 0001
python manage.py migrate services 0005_city
python manage.py migrate seo 0002
python manage.py migrate core 0020_clientlogo_testimonial_alter_sitesettings_address_and_more
# Code : revenir à la version de production actuelle
git checkout de9933c              # = origin/seo-overhaul au moment de l'audit
python manage.py collectstatic --noinput && touch tmp/restart.txt
# Le widget CRM ne fait pas partie de de9933c : le remettre à la main dans base.html s'il le faut.
```
Remarque : les migrations de données (réparation de l'encodage, liens, meta EN/AR, statut du blog) ont un retour arrière « no-op » : elles corrigent des données sans les remettre dans leur état d'origine, qui était erroné. Les briefs de blog et les pages secteurs en brouillon sont supprimés par leur retour arrière.
