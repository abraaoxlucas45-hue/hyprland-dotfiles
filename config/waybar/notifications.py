from pathlib import Path
import os, gi, json, subprocess, sys, fcntl
gi.require_version('Gtk','3.0')
gi.require_version('GtkLayerShell','0.1')
from gi.repository import Gtk, GtkLayerShell as Layer, Gdk, GLib, Gio
lock=open(GLib.get_user_runtime_dir()+'/waybar-notifications.lock','w')
try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
except BlockingIOError: sys.exit()
w=Gtk.Window()
Layer.init_for_window(w)
Layer.set_layer(w,Layer.Layer.OVERLAY)
Layer.set_keyboard_mode(w,Layer.KeyboardMode.EXCLUSIVE)
for edge in (Layer.Edge.TOP,Layer.Edge.RIGHT):
    Layer.set_anchor(w,edge,True)
    Layer.set_margin(w,edge,10)
css=Gtk.CssProvider()
css.load_from_data(Path(__file__).with_name("atlas.css").read_bytes() + b"""
window {background:@atlas_base;border:1px solid @atlas_accent;border-radius:14px;}
label {color:@atlas_foreground;font:10pt sans;}
#title {color:@atlas_accent;font:bold 13pt sans;}
#app {color:@atlas_bright;font:bold 9pt sans;}
#summary {font-weight:bold;}
#body {color:@atlas_foreground;}
#card,button {background:@atlas_panel;border-radius:10px;padding:10px;}
#card:hover, button:hover {background:@atlas_selected;}
""")
Gtk.StyleContext.add_provider_for_screen(w.get_screen(),css,800)
def box():
    return Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=8)
root=box()
root.set_border_width(14)
w.add(root)
def label(parent,name,value):
    l=Gtk.Label(label=value,xalign=0)
    l.set_name(name)
    l.set_line_wrap(True)
    l.set_line_wrap_mode(2)
    l.set_max_width_chars(42)
    parent.pack_start(l,False,False,0)
head=Gtk.Box()
root.add(head)
label(head,'title','Notificações')
close=Gtk.Button(label='Fechar')
close.connect('clicked',lambda *_: w.destroy())
head.pack_end(close,False,False,0)
scroll=Gtk.ScrolledWindow()
scroll.set_policy(Gtk.PolicyType.NEVER,Gtk.PolicyType.AUTOMATIC)
scroll.set_size_request(370,420)
root.add(scroll)
items=box()
scroll.add(items)
def open_notification(button, n, invoke):
    if invoke:
        result = subprocess.run(['makoctl','invoke','-n',str(n['id']),'default'])
        if result.returncode == 0:
            w.destroy()
            return
    app = (n.get('desktop_entry') or n.get('app_name') or '').removesuffix('.desktop')
    try:
        clients = json.loads(subprocess.check_output(['hyprctl','clients','-j']))
        for client in sorted(clients, key=lambda c: c.get('focusHistoryID',999)):
            if app and app.casefold() == client['class'].casefold():
                result = subprocess.run(['hyprctl','dispatch','focuswindow',
                                         'address:'+client['address']],capture_output=True)
                if result.returncode == 0 and result.stdout.strip() == b'ok':
                    w.destroy()
                    return
    except (OSError, ValueError, subprocess.CalledProcessError):
        pass
    ids = {app.casefold()+'.desktop'}
    if app == 'google-chrome':
        ids.add('com.google.chrome.desktop')
    for info in Gio.AppInfo.get_all():
        if (info.get_id() or '').casefold() in ids and info.should_show():
            try:
                if info.launch([], None):
                    w.destroy()
                    return
            except GLib.Error:
                pass
    button.set_tooltip_text('Não foi possível abrir o aplicativo')
    label(button.get_child(),'body','Não foi possível abrir o aplicativo')
    button.show_all()
    button.set_sensitive(False)

state=Path(GLib.get_user_runtime_dir())/'waybar-dismissed.json'
pid=subprocess.check_output(['pgrep','-u',str(os.getuid()),'-x','mako'],text=True).strip()
try:
    hidden=set(json.loads(state.read_text()).get(pid,[]))
except (OSError,ValueError):
    hidden=set()
previous=None
def clear_notifications(button, ids):
    active={n['id'] for n in previous[0]}
    for nid in ids:
        if nid in active:
            subprocess.run(['makoctl','dismiss','-h','-n',str(nid)])
        hidden.add(nid)
    state.write_text(json.dumps({pid:list(hidden)}))
    refresh()

clear_all=Gtk.Button(label='Limpar tudo')
clear_all.connect('clicked',lambda b: clear_notifications(b, [n['id'] for group in previous for n in group if 'id' in n]))
head.pack_end(clear_all,False,False,6)

def refresh():
    global previous
    try:
        data=[json.loads(subprocess.check_output(['makoctl',cmd,'-j'])) for cmd in ('list','history')]
    except (ValueError,subprocess.CalledProcessError):
        data=[[],[dict(summary='Não foi possível consultar o Mako.')]]
    data[1]=[n for n in data[1] if n.get('id') not in hidden]
    clear_all.set_sensitive(any('id' in n for group in data for n in group))
    if previous==data: return True
    previous=data
    for child in items.get_children(): child.destroy()
    if not any(data): label(items,'body','Nenhuma notificação recente.')
    for group,entries in zip(('Agora','Histórico'),data):
        if entries: label(items,'body',group)
        for n in entries:
            card=box()
            button=Gtk.Button()
            button.set_name('card')
            button.add(card)
            invoke=group=='Agora' and 'default' in (n.get('actions') or {})
            button.set_tooltip_text('Abrir notificação' if invoke else 'Abrir aplicativo')
            button.connect('clicked',open_notification,n,invoke)
            row=Gtk.Box(spacing=6)
            items.pack_start(row,False,False,0)
            row.pack_start(button,True,True,0)
            if 'id' in n:
                remove=Gtk.Button(label='×')
                remove.set_valign(Gtk.Align.START)
                remove.set_tooltip_text('Limpar notificação')
                remove.connect('clicked',clear_notifications,[n['id']])
                row.pack_end(remove,False,False,0)
            for key,style in [('app_name','app'),('summary','summary'),('body','body')]:
                if n.get(key): label(card,style,n[key])
    items.show_all()
    return True
refresh()
GLib.timeout_add_seconds(2,refresh)
w.connect('key-press-event',lambda _,e: w.destroy() if e.keyval==Gdk.KEY_Escape else False)
w.connect('destroy',Gtk.main_quit)
w.show_all()
if '--test' in sys.argv: GLib.timeout_add(250,w.destroy)
Gtk.main()
