#!/usr/bin/python3
import re
import fcntl, hashlib, os, subprocess as sp, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

home = Path.home()
folder = home / 'Imagens/wallpapers'
current = home / '.config/hypr/wallpaper_effects/.wallpaper_current'
cache = home / '.cache/atlas-wall'
cache.mkdir(parents=True, exist_ok=True)
worker = '--cache' in sys.argv
lock = (cache / ('cache.lock' if worker else 'lock')).open('w')
try:
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
except BlockingIOError:
    sys.exit()

def thumbnail_path(p):
    key = hashlib.sha256(f'{p}:{p.stat().st_mtime_ns}'.encode()).hexdigest()
    return cache / (key+'.jpg')

def thumbnail(p):
    dest = thumbnail_path(p)
    if not dest.exists():
        tmp = dest.with_suffix('.tmp.jpg')
        result = sp.run(['magick','-limit','thread','1',str(p)+'[0]','-auto-orient',
                         '-thumbnail','384x216^','-gravity','center','-extent','384x216',str(tmp)], timeout=20)
        if result.returncode:
            return None
        tmp.replace(dest)
    return dest


def palette(path):
    from PIL import Image
    from colorsys import rgb_to_hls, hls_to_rgb
    with Image.open(path) as im:
        im.thumbnail((180,180))
        colors = im.convert('RGB').quantize(24).convert('RGB').getcolors()
    def score(item):
        count, rgb = item
        chroma = (max(rgb)-min(rgb))/255
        return count**0.55 * (0.025+chroma)
    rgb = max(colors,key=score)[1]
    hue, _, sat = rgb_to_hls(*(v/255 for v in rgb))
    if max(rgb)-min(rgb)<10:
        sat=0
    else:
        sat=max(.48,min(.88,sat))
    def color(light, strength=1, shift=0):
        return ''.join(f'{round(v*255):02x}' for v in hls_to_rgb((hue+shift)%1,light,sat*strength))
    return dict(accent=color(.72), endtone=color(.59,1,.065), bright=color(.84),
                base=color(.075,.28), panel=color(.155,.24), selected=color(.22,.51),
                edge=color(.33,.38), ink=color(.10,.6), foreground=color(.94,.43))

theme_css = home / '.config/waybar/atlas.css'

def selector_theme():
    try:
        colors = dict(re.findall(r'@define-color atlas_(\w+) #([0-9a-fA-F]{6});', theme_css.read_text()))
        return theme % colors
    except (OSError, KeyError):
        return theme % palette(current)

def update_theme():
    colors=palette(current)
    lua=home/'.config/hypr/atlas.lua'
    lock_palette = home/'.config/hypr/atlas-lock.conf'
    mako = home/'.config/mako/atlas.conf'
    for file, data in [
        (mako, 'background-color=#%(base)s\ntext-color=#%(foreground)s\nborder-color=#%(accent)s\n' % colors),
        (lock_palette, ''.join('$atlas_%s = %s\n' % pair for pair in colors.items())),
        (theme_css, ''.join('@define-color atlas_%s #%s;\n' % pair for pair in colors.items())),
        (lua, 'return {"%(accent)s","%(endtone)s","%(panel)s"}\n' % colors)]:
        with tempfile.NamedTemporaryFile(mode='w',dir=file.parent,delete=False) as tmp:
            tmp.write(data)
        os.replace(tmp.name,file)
    sp.run(['makoctl','reload'])
    sp.run(['hyprctl','reload'])
    sp.run(['pkill','-USR2','-u',str(os.getuid()),'-x','waybar'])

def apply(p):
    old = []
    for proc in Path('/proc').glob('[0-9]*'):
        try:
            args = (proc/'cmdline').read_bytes().split(b'\0')
            if proc.stat().st_uid == os.getuid() and args == [b'swaybg',b'-m',b'fill',b'-i',bytes(current),b'']:
                old.append(int(proc.name))
        except OSError:
            continue
    with tempfile.NamedTemporaryFile(dir=current.parent) as tmp:
        sp.run(['magick',str(p)+'[0]','-auto-orient','png:'+tmp.name],check=True)
        backup = current.with_name('.atlas-previous.png')
        os.replace(current,backup)
        try:
            os.link(tmp.name,current)
            child = sp.Popen(['swaybg','-m','fill','-i',str(current)],start_new_session=True,
                             stdout=sp.DEVNULL,stderr=sp.DEVNULL,stdin=sp.DEVNULL)
            time.sleep(0.6)
            if child.poll() is not None:
                raise RuntimeError('swaybg')
        except Exception:
            os.replace(backup,current)
            raise
    for pid in old:
        try:
            os.kill(pid,15)
        except ProcessLookupError:
            pass

    update_theme()

theme = """
* { background-color: transparent; text-color: #%(foreground)s; font: "Sans 11"; }
window { width: 940px; background-color: #%(base)s; border: 2px; border-color: #%(accent)s; border-radius: 16px; padding: 20px; }
mainbox { children: [inputbar,listview]; spacing: 16px; }
inputbar { children: [prompt,entry]; spacing: 16px; padding: 10px; }
prompt { text-color: #%(accent)s; }
entry { placeholder-color: #%(bright)s; placeholder: "Buscar imagem…"; }
listview { columns: 4; lines: 3; layout: vertical; flow: horizontal; spacing: 8px; }
element { orientation: vertical; padding: 8px; spacing: 6px; border-radius: 9px; background-color: #%(panel)s; }
element selected { background-color: #%(accent)s; text-color: #%(ink)s; }
element-icon { size: 192px; horizontal-align: 0.5; }
element-text { horizontal-align: 0.5; text-color: inherit; }
"""
def main():
    if '--test-apply' in sys.argv:
        apply(current)
        return
    files = sorted(p for p in folder.rglob('*') if p.suffix.lower() in {'.jpg','.jpeg','.png','.webp'} and p.is_file())
    if worker:
        with ThreadPoolExecutor(2) as pool:
            for future in [pool.submit(thumbnail, p) for p in files]:
                try:
                    future.result()
                except (OSError, sp.TimeoutExpired):
                    continue
        return

    items = []
    missing = False
    for p in files:
        try:
            icon = thumbnail_path(p)
        except OSError:
            continue
        if not icon.exists():
            missing = True
            icon = p
        items.append((p, icon))
    if missing and '--test' not in sys.argv:
        sp.Popen([sys.executable, __file__, '--cache'], start_new_session=True,
                 stdin=sp.DEVNULL, stdout=sp.DEVNULL, stderr=sp.DEVNULL)
    if not items:
        raise RuntimeError('Nenhuma imagem encontrada')
    rows = ''.join(p.stem.replace('\n',' ')+'\0icon\x1f'+str(t)+'\n' for p,t in items)
    cmd = ['rofi','-no-config','-dmenu','-show-icons','-no-custom','-format','i','-p','Wallpapers','-theme-str',selector_theme()]
    if '--test' in sys.argv:
        cmd += ['-filter', 'Star-moon-wallpaper','-auto-select']
    result = sp.run(cmd,input=rows,text=True,capture_output=True)
    if '--test' in sys.argv:
        print(len(items),result.returncode,result.stdout,result.stderr)
        assert result.returncode == 0
    elif result.returncode == 0:
        apply(items[int(result.stdout)][0])
    elif result.returncode != 1:
        raise RuntimeError(result.stderr)

try:
    main()
except Exception as error:
    sp.run(['notify-send','Wallpapers',str(error)])
    raise
