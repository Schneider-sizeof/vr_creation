"""
Build a self-hosted Font Awesome subset containing only the icons the site uses.

Replaces the former cdnjs `all.min.css` (~100 KB CSS + up to ~280 KB of fonts)
with a small CSS file and subset WOFF2 fonts served from /static/.

Icon names are collected from:
  * templates, static JS and Python sources (regex on `fa-<name>`);
  * icon fields stored in the database (services, strengths, values, steps,
    strategic successes, promotion deliverables, sectors…), when reachable;
  * EXTRA_ICONS below (a reserve of common business icons so that an admin
    picking a usual icon still gets a glyph).

Usage (developer machine, after `cd frontend && npm ci`):
    python manage.py build_icons
Then commit static/vendor/fontawesome/.

Requires: fonttools + brotli (`pip install fonttools brotli`), build-time only.
"""
import re
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

ICON_RE = re.compile(r'\bfa-([a-z0-9]+(?:-[a-z0-9]+)*)')

# Class names that are FA utilities, not icons.
NON_ICON = {
    'solid', 'regular', 'brands', 'classic', 'sharp', 'light', 'thin', 'duotone',
    'xs', 'sm', 'lg', 'xl', '2xs', '2xl', '1x', '2x', '3x', '4x', '5x', '6x', '7x',
    '8x', '9x', '10x', 'fw', 'ul', 'li', 'border', 'pull-left', 'pull-right',
    'spin', 'pulse', 'spin-pulse', 'spin-reverse', 'beat', 'fade', 'beat-fade',
    'bounce', 'flip', 'shake', 'rotate-90', 'rotate-180', 'rotate-270',
    'flip-horizontal', 'flip-vertical', 'flip-both', 'rotate-by', 'stack',
    'stack-1x', 'stack-2x', 'inverse', 'sr-only', 'sr-only-focusable', 'style',
}

# Pro-only or renamed icons found in content -> free equivalent.
ALIASES = {
    'calendar-star': 'calendar-check',
}

EXTRA_ICONS = """
arrow-right arrow-left arrow-up arrow-down chevron-right chevron-left chevron-down chevron-up
check check-circle circle-check times xmark plus minus search search-plus
phone phone-alt envelope map-marker-alt map-marked-alt location-dot globe link external-link-alt
building city home house store shop hotel industry landmark warehouse briefcase user user-tie users
handshake bullseye chart-line chart-bar rocket lightbulb star award trophy medal certificate
cube cubes vr-cardboard camera camera-retro video film image images photo-film drone
palette pen-nib paint-brush ruler-combined compass drafting-compass layer-group shapes
laptop-code code desktop mobile-alt tablet-alt wifi cloud download upload share-alt
clock calendar calendar-alt calendar-check hourglass-half stopwatch bolt sun moon leaf tree
gift tag tags percent coins money-bill-wave credit-card file-alt file-image file-pdf folder
quote-left quote-right comments comment info-circle question-circle exclamation-triangle
eye eye-slash lock unlock shield-alt key cog cogs sliders-h tools wrench magic wand-magic-sparkles
play play-circle pause expand compress compress-arrows-alt street-view panorama map route
graduation-cap book book-open newspaper pen edit heart thumbs-up smile gem crown fingerprint
paper-plane bars ellipsis-h cookie-bite crosshairs history sync-alt redo undo
facebook-f instagram linkedin-in youtube tiktok x-twitter twitter whatsapp google behance pinterest
""".split()

DB_ICON_FIELDS = [
    ('services', 'Service', 'icon'),
    ('core', 'Strength', 'icon'),
    ('core', 'Value', 'icon'),
    ('core', 'ProcessStep', 'icon'),
    ('core', 'StrategicSuccess', 'icon'),
    ('core', 'PromotionDeliverable', 'icon'),
    ('portfolio', 'Sector', 'icon'),
    ('sectors', 'SectorPage', 'icon'),
]


class Command(BaseCommand):
    help = 'Build the self-hosted Font Awesome subset (CSS + WOFF2) from the icons actually used.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--fa-dir', default=str(Path(settings.BASE_DIR) / 'frontend' / 'node_modules' / '@fortawesome' / 'fontawesome-free'),
            help='Path to the @fortawesome/fontawesome-free package (npm).',
        )
        parser.add_argument(
            '--out', default=str(Path(settings.BASE_DIR) / 'static' / 'vendor' / 'fontawesome'),
            help='Output directory.',
        )
        parser.add_argument('--no-db', action='store_true', help='Do not read icon fields from the database.')

    # ------------------------------------------------------------------
    def handle(self, *args, **opts):
        try:
            from fontTools import subset as ft_subset
        except ImportError as exc:  # pragma: no cover
            raise CommandError('fonttools is required: pip install fonttools brotli') from exc

        fa_dir = Path(opts['fa_dir'])
        css_path = fa_dir / 'css' / 'all.css'
        if not css_path.exists():
            raise CommandError(f'Font Awesome not found at {fa_dir} (run `npm ci` in frontend/).')
        out = Path(opts['out'])
        (out / 'webfonts').mkdir(parents=True, exist_ok=True)

        css = css_path.read_text(encoding='utf-8')
        brands_start = css.index('.fa-monero:before')
        # icon name -> codepoint, separately for brands and classic styles
        classic, brands = {}, {}
        rule_re = re.compile(r'((?:\.fa-[a-z0-9-]+::?before,?\s*)+)\{\s*content:\s*"\\([0-9a-f]+)";\s*\}')
        for m in rule_re.finditer(css):
            target = brands if m.start() >= brands_start else classic
            for name in re.findall(r'\.fa-([a-z0-9-]+)::?before', m.group(1)):
                target.setdefault(name, m.group(2))

        used = self.collect_used(no_db=opts['no_db'])
        used |= set(EXTRA_ICONS)
        used = {ALIASES.get(n, n) for n in used} - NON_ICON

        classic_used = {n: classic[n] for n in sorted(used) if n in classic}
        brands_used = {n: brands[n] for n in sorted(used) if n in brands and n not in classic}
        unknown = sorted(n for n in used if n not in classic and n not in brands)

        # ---- fonts ---------------------------------------------------
        cps_classic = sorted({int(cp, 16) for cp in classic_used.values()})
        cps_brands = sorted({int(cp, 16) for cp in brands_used.values()})
        sizes = {}
        for src, dst, cps in (
            ('fa-solid-900.ttf', 'fa-solid-900.subset.woff2', cps_classic),
            ('fa-regular-400.ttf', 'fa-regular-400.subset.woff2', cps_classic),
            ('fa-brands-400.ttf', 'fa-brands-400.subset.woff2', cps_brands),
        ):
            options = ft_subset.Options()
            options.flavor = 'woff2'
            options.layout_features = ['*']
            options.ignore_missing_unicodes = True
            font = ft_subset.load_font(str(fa_dir / 'webfonts' / src), options)
            subsetter = ft_subset.Subsetter(options)
            subsetter.populate(unicodes=cps)
            subsetter.subset(font)
            ft_subset.save_font(font, str(out / 'webfonts' / dst), options)
            sizes[dst] = (out / 'webfonts' / dst).stat().st_size

        # ---- CSS -----------------------------------------------------
        core = css[:css.index('.fa-0::before')]
        core = core.replace('font-display: block', 'font-display: swap')
        parts = [core.strip()]
        for name, cp in classic_used.items():
            parts.append(f'.fa-{name}::before{{content:"\\{cp}"}}')
        for alias, real in ALIASES.items():
            if real in classic_used:
                parts.append(f'.fa-{alias}::before{{content:"\\{classic_used[real]}"}}')
        parts.append(
            ":root,:host{--fa-style-family-brands:'Font Awesome 6 Brands';--fa-font-brands:normal 400 1em/1 'Font Awesome 6 Brands';"
            "--fa-style-family-classic:'Font Awesome 6 Free';--fa-font-regular:normal 400 1em/1 'Font Awesome 6 Free';"
            "--fa-font-solid:normal 900 1em/1 'Font Awesome 6 Free'}"
        )
        parts.append("@font-face{font-family:'Font Awesome 6 Brands';font-style:normal;font-weight:400;font-display:swap;src:url(webfonts/fa-brands-400.subset.woff2) format('woff2')}")
        parts.append("@font-face{font-family:'Font Awesome 6 Free';font-style:normal;font-weight:400;font-display:swap;src:url(webfonts/fa-regular-400.subset.woff2) format('woff2')}")
        parts.append("@font-face{font-family:'Font Awesome 6 Free';font-style:normal;font-weight:900;font-display:swap;src:url(webfonts/fa-solid-900.subset.woff2) format('woff2')}")
        parts.append('.fab,.fa-brands{font-weight:400}.far,.fa-regular{font-weight:400}.fas,.fa-solid{font-weight:900}')
        for name, cp in brands_used.items():
            parts.append(f'.fa-{name}:before{{content:"\\{cp}"}}')

        text = '\n'.join(parts)
        # light minification
        text = re.sub(r'/\*(?!!).*?\*/', '', text, flags=re.S)
        text = re.sub(r'\s*\n\s*', '', text)
        text = re.sub(r'\s*([{};:,])\s*', r'\1', text)
        header = '/*! Font Awesome Free 6.4.0 subset - https://fontawesome.com/license/free (Icons: CC BY 4.0, Fonts: SIL OFL 1.1, Code: MIT) */\n'
        (out / 'fa-subset.min.css').write_text(header + text, encoding='utf-8')

        self.stdout.write(self.style.SUCCESS(
            f'{len(classic_used)} classic + {len(brands_used)} brand icons -> {out}'
        ))
        for k, v in sizes.items():
            self.stdout.write(f'  {k}: {v / 1024:.1f} KB')
        self.stdout.write(f'  fa-subset.min.css: {(out / "fa-subset.min.css").stat().st_size / 1024:.1f} KB')
        if unknown:
            self.stdout.write(self.style.WARNING('Not found in FA Free 6.4 (ignored): ' + ', '.join(unknown)))

    # ------------------------------------------------------------------
    def collect_used(self, no_db=False):
        base = Path(settings.BASE_DIR)
        names = set()
        globs = ['templates/**/*.html', 'apps/**/*.html', 'static/js/**/*.js', 'apps/**/*.py']
        for pattern in globs:
            for path in base.glob(pattern):
                if 'build_icons.py' in path.name:
                    continue
                try:
                    names.update(ICON_RE.findall(path.read_text(encoding='utf-8', errors='ignore')))
                except OSError:
                    continue
        if not no_db:
            from django.apps import apps as django_apps
            for app_label, model_name, field in DB_ICON_FIELDS:
                try:
                    model = django_apps.get_model(app_label, model_name)
                    for value in model.objects.values_list(field, flat=True):
                        names.update(ICON_RE.findall(value or ''))
                except Exception:
                    continue
        return names
