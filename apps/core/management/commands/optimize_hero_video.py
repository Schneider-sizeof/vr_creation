"""
Compress the homepage hero background video with ffmpeg and (optionally)
extract a poster frame.

    python manage.py optimize_hero_video                 # dry run: writes files, prints sizes
    python manage.py optimize_hero_video --apply         # also points SiteSettings.hero_video to the new file
    python manage.py optimize_hero_video --poster        # extract a poster if none is set (and --apply to save it)

Output: media/site/hero/<stem>-720p.mp4 (H.264, no audio track, +faststart).
The original upload is kept on disk, so rollback = re-select it in the admin.
Requires the `ffmpeg` binary on the server (or run locally and upload the result).
"""
import os
import shutil
import subprocess

from django.core.files import File
from django.core.management.base import BaseCommand, CommandError

from apps.core.images import generate_variants
from apps.core.models import SiteSettings


class Command(BaseCommand):
    help = 'Compress the hero video (720p H.264, no audio, faststart) and optionally create a poster.'

    def add_arguments(self, parser):
        parser.add_argument('--apply', action='store_true', help='Save the new file(s) on SiteSettings.')
        parser.add_argument('--poster', action='store_true', help='Extract a poster frame when none is set.')
        parser.add_argument('--height', type=int, default=720)
        parser.add_argument('--crf', type=int, default=28)
        parser.add_argument('--max-seconds', type=int, default=0, help='Trim to N seconds (0 = keep full length).')

    def handle(self, *args, **opts):
        ffmpeg = shutil.which('ffmpeg')
        if not ffmpeg:
            raise CommandError('ffmpeg not found. Install it or run this command on a machine that has it.')
        s = SiteSettings.load()
        if not s.hero_video:
            raise CommandError('No hero video configured in SiteSettings.')
        src = s.hero_video.path
        stem, _ext = os.path.splitext(os.path.basename(src))
        if stem.endswith(f'-{opts["height"]}p'):
            self.stdout.write('Hero video already optimised.')
            return
        out = os.path.join(os.path.dirname(src), f'{stem}-{opts["height"]}p.mp4')
        cmd = [ffmpeg, '-y', '-i', src]
        if opts['max_seconds']:
            cmd += ['-t', str(opts['max_seconds'])]
        cmd += [
            '-an', '-vf', f'scale=-2:{opts["height"]}:flags=lanczos,fps=30',
            '-c:v', 'libx264', '-preset', 'slow', '-crf', str(opts['crf']),
            '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out,
        ]
        self.stdout.write(' '.join(cmd))
        subprocess.run(cmd, check=True, capture_output=True)
        before, after = os.path.getsize(src), os.path.getsize(out)
        self.stdout.write(self.style.SUCCESS(
            f'{before / 1048576:.2f} MiB -> {after / 1048576:.2f} MiB ({out})'))

        if opts['poster'] and not s.hero_video_poster:
            poster = os.path.join(os.path.dirname(src), f'{stem}-poster.jpg')
            subprocess.run([ffmpeg, '-y', '-ss', '1', '-i', src, '-frames:v', '1',
                            '-vf', 'scale=1920:-2', '-q:v', '3', poster], check=True, capture_output=True)
            self.stdout.write(f'Poster: {poster}')
            if opts['apply']:
                with open(poster, 'rb') as fh:
                    s.hero_video_poster.save(os.path.basename(poster), File(fh), save=False)

        if opts['apply']:
            rel = os.path.relpath(out, os.path.dirname(s.hero_video.path))
            s.hero_video.name = os.path.join(os.path.dirname(s.hero_video.name), rel).replace('\\', '/')
            s.save()
            if s.hero_video_poster:
                generate_variants(s.hero_video_poster.name)
            self.stdout.write(self.style.SUCCESS('SiteSettings updated.'))
        else:
            self.stdout.write('Dry run: re-run with --apply to use the compressed video.')
