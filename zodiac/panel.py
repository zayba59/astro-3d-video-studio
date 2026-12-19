"""Build a portable, dependency-free local gallery next to the rendered files."""

from datetime import date
from html import escape
from pathlib import Path

MONTHS = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
DAYS = "Pazartesi Salı Çarşamba Perşembe Cuma Cumartesi Pazar".split()
ELEMENTS = ("Ateş", "Toprak", "Hava", "Su")


def build(data, folder, voiced=False):
    day = date.fromisoformat(data["date"])
    stamp = f"{day.day} {MONTHS[day.month-1]} {day.year}"
    voice = "Google TTS seslendirmeli" if voiced else "Seslendirmesiz ön izleme"
    signs = data["signs"]
    if len(signs) != 12:
        raise ValueError("Panel için 12 burç gerekli.")
    featured = dict(name="12 burç", theme="Bir dakikada tüm burçlar",
                    brief="Koç’tan Balık’a, her burç için günün kısa yorumu.")
    cards = []
    for i, item in enumerate([featured, *signs]):
        name, theme, brief = (escape(item[key]) for key in ("name", "theme", "brief"))
        stem = f"{i:02}"
        title = name if i else "12 burç, bir dakika"
        label = ELEMENTS[(i-1) % 4] if i else "Günün özeti"
        duration = "00:55" if i else "01:00"
        symbol = f'<span class="sign" aria-hidden="true">&#{9799+i};&#xfe0e;</span>' if i else ""
        tags = f"#{name} " if i else ""
        caption = (f"{stamp} · {name} | {theme}\n\n{brief}\n\n"
                   f"Eğlence amaçlı günlük yorum.\n{tags}#GünlükBurçYorumları #KâhinZayba")
        cards.append(f"""
<article class="{'tile' if i else 'featured'}" data-group="{label}" data-stem="{stem}">
  <button class="poster" type="button" data-play aria-label="{name} videosunu izle">
    <img src="{stem}.jpg" alt="" width="360" height="640">
    <span class="play"><svg aria-hidden="true"><use href="#play"/></svg></span>
    <span class="duration">{duration}</span>
  </button>
  <div class="detail">
    <div class="element">{symbol}{label}</div>
    <h{'3' if i else '2'}>{title}</h{'3' if i else '2'}>
    <p class="theme">{theme if i else brief}</p>
    <div class="actions">
      <a class="save" href="{stem}.mp4" download="Zayba-{day}-{stem}.mp4" aria-label="{name} videosunu MP4 olarak indir">
        <svg aria-hidden="true"><use href="#arrow"/></svg>{'MP4 indir' if i else 'Videoyu indir'}</a>
      <button class="open" type="button" data-play aria-label="{name} videosunu ve açıklamasını aç">{'Detay' if i else 'İzle'}</button>
    </div>
    <template><span class="info">{brief}</span><span class="caption">{caption}</span></template>
  </div>
</article>""")
    html = f"""<!doctype html>
<html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kâhin Zayba · Günlük burçlar · {stamp}</title>
<style>{STYLE}</style></head><body>
<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" style="position:absolute;width:0;height:0">
<symbol id="play" viewBox="0 0 24 24"><path d="M7 4l13 8-13 8z" fill="currentColor"/></symbol>
<symbol id="arrow" viewBox="0 0 24 24"><path d="M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/></symbol>
</svg>
<header><div class="logo"><svg viewBox="0 0 52 52" width="46" height="46" aria-hidden="true">
<g stroke="currentColor" fill="none"><ellipse cx="26" cy="26" rx="24" ry="9" transform="rotate(-34 26 26)"/>
<circle cx="26" cy="26" r="17"/></g><path fill="currentColor" d="M26 10 Q28 24 38 26 Q28 28 26 42 Q24 28 14 26 Q24 24 26 10"/></svg>
KÂHİN ZAYBA</div><time datetime="{day}">{stamp} <span>· {DAYS[day.weekday()]}</span></time></header>
<main><section class="intro"><h1>Günlük burç yorumları</h1>
<p>{voice} <span>·</span> Altyazı ve müzik</p></section>
{cards[0]}
<div class="heading"><h2>Burcunu seç</h2>
<label class="search"><svg width="19" height="19" viewBox="0 0 24 24" aria-hidden="true"><circle cx="10" cy="10" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="m15 15 6 6" stroke="currentColor" stroke-width="2"/></svg>
<input id="q" type="search" aria-label="Burç veya tema ara" placeholder="Burç veya tema ara"></label></div>
<div class="filters" role="group" aria-label="Element seç">
{''.join(f'<button aria-pressed="{str(j==0).lower()}">{opt}</button>' for j,opt in enumerate(('Tümü',*ELEMENTS)))}
</div>
<div class="grid">{''.join(cards[1:])}</div>
<p id="empty" role="status" hidden>Eşleşme yok. Arama sözcüğünü veya elementi değiştir.</p>
</main><footer>Yorumlar eğlence amaçlıdır. Videoları izlemek, altyazı dosyasını almak veya açıklamayı kopyalamak için kapağa dokun.</footer>
<dialog aria-labelledby="title">
<button class="close" aria-label="Kapat" type="button">×</button>
<div class="viewer"><video controls playsinline preload="none" aria-label="Burç videosu"></video>
<div class="meta"><div class="element">{stamp}</div><h2 id="title"></h2>
<p id="summary"></p><div class="actions"><a id="mp4" class="save">MP4 indir</a><a id="srt" class="open">SRT indir</a></div>
<label for="caption">Paylaşım metni</label><textarea id="caption" readonly rows="6"></textarea>
<button id="copy" class="open">Metni kopyala</button><p id="notice" role="status"></p></div></div>
</dialog>
<script>{SCRIPT}</script></body></html>"""
    path = Path(folder) / "index.html"
    path.write_text(html, encoding="utf-8")
    return path


STYLE = """
*{box-sizing:border-box}
:root{color-scheme:dark;--gold:#f9d89d;--dim:#cebed6;--border:#48364f}
body{margin:0 auto;max-width:1180px;padding:0 32px;font:16px/1.45 system-ui,sans-serif;
color:#fff9f3;background:radial-gradient(ellipse at 40% 0,#34203e 0,transparent 640px),#130f1b}
button,input,textarea{font:inherit;color:inherit}
a,button{cursor:pointer;color:inherit;border:0;padding:0;text-decoration:none;background:transparent}
:focus-visible{outline:3px solid #fff;outline-offset:3px}
header,footer,.logo,.heading,.actions,.filters,.search,.element,.save,.open,.intro{display:flex;align-items:center}
header,.heading,.intro{justify-content:space-between;gap:14px}
header{padding:18px 0;border-bottom:1px solid var(--border)}
.logo{color:var(--gold);letter-spacing:.18em;font:600 17px Georgia,serif;gap:9px}
time,.intro p,footer,.theme,.meta p{color:var(--dim)}
time{font-size:14px}
h1,h2,h3{font:400 37px/1.06 Georgia,serif;letter-spacing:-.02em;margin:0}
h1{font-size:clamp(37px,4.6vw,60px)}
.intro{margin:38px 0 26px;flex-wrap:wrap}.intro p{margin:0;font-size:14px}.intro span{color:var(--gold)}
article{overflow:hidden;border:1px solid var(--border);border-radius:19px;background:#211829}
.featured{display:flex;gap:clamp(22px,4vw,54px);align-items:center;
background:radial-gradient(circle at 100% 90%,#60437755,transparent 40%),
repeating-radial-gradient(circle at 89% 48%,transparent 0 52px,#f1c79419 53px,transparent 54px),linear-gradient(110deg,#39224d,#221831)}
.featured .poster{width:184px;flex:none}
.featured .detail{max-width:650px;padding:20px 24px 20px 0}
.featured h2{font-size:clamp(33px,4.5vw,54px);margin:12px 0}
.featured .theme{font-size:17px;margin:12px 0 24px}
.poster{position:relative;width:100%;display:block;isolation:isolate}
.poster img{width:100%;height:auto;display:block}
.poster:focus-visible{outline-offset:-4px}
.duration,.play{position:absolute;display:grid;place-items:center;background:#110d19c9}
.play{top:44%;left:50%;border-radius:50%;width:50px;height:50px;transform:translate(-50%,-50%);border:1px solid #fff9;color:#fff}
.play svg{width:26px;height:26px}.poster:hover .play{background:var(--gold);color:#291528}
.duration{right:10px;bottom:10px;border-radius:7px;font-size:12px;font-weight:600;padding:3px 8px}
.element{color:var(--gold);text-transform:uppercase;letter-spacing:.14em;font-size:12px;font-weight:600;gap:7px}
.sign{font:22px/1 "DejaVu Sans","Segoe UI Symbol",sans-serif;letter-spacing:0}
.actions{gap:8px}.save,.open,.filters button{min-height:42px;font-weight:600;font-size:14px;border-radius:11px}
.save,.open{justify-content:center;padding:8px 18px;gap:7px}
.save{background:var(--gold);color:#281421}.save:hover{background:#ffe7be}.save svg{width:18px;height:18px}
.open,.filters button{border:1px solid #715779}.open:hover,.filters button:hover{background:#4c3555}
.heading{margin:52px 0 18px;flex-wrap:wrap}
.search{border:1px solid var(--border);padding:10px 14px;gap:10px;border-radius:12px;color:var(--dim);background:#241a2d}
input{width:205px;border:0;background:none}input::placeholder{color:var(--dim)}
.filters{gap:8px;flex-wrap:wrap;margin-bottom:24px}
.filters button{padding:4px 18px;border-radius:40px;color:var(--dim)}
.filters button[aria-pressed=true]{background:var(--gold);color:#291528;border-color:var(--gold)}
.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px}
.tile .detail{padding:18px}.tile h3{font-size:32px;margin:10px 0 4px}
.tile p{font-size:15px;margin:0 0 14px;min-height:2.9em}
.tile .actions>*{padding:8px 9px;flex:auto}
footer{font-size:14px;margin:44px 0;border-top:1px solid var(--border);padding-top:24px}
dialog{position:relative;width:min(900px,96vw);max-width:96vw;max-height:93vh;border:1px solid var(--border);border-radius:18px;padding:0;background:#211829;color:inherit}
dialog::backdrop{background:#07050ddb}
body:has(dialog[open]){overflow:hidden}
.close{position:absolute;right:9px;top:9px;width:44px;height:44px;font-size:28px;background:#170f22e8;line-height:1;border-radius:50%}
.viewer{display:grid;grid-template-columns:44% 56%}
video{display:block;background:#0a0611;width:100%;height:100%;max-height:88vh;aspect-ratio:9/16}
.meta{padding:46px 30px 20px}.meta h2{margin:12px 0}.meta label{display:block;margin:28px 0 8px}
textarea{padding:10px;resize:vertical;background:#180f21;border:1px solid var(--border);border-radius:9px;width:100%;font-size:14px}
#copy{margin-top:10px}#notice{font-size:14px;min-height:20px}
@media(max-width:1000px){.grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:800px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.viewer{display:block}video{height:51vh}.meta{padding:22px}dialog{width:520px}}
@media(max-width:620px){
body{padding:0 14px}.logo{font-size:13px;letter-spacing:.09em;gap:4px}.logo svg{width:30px;height:34px}
time{font-size:12px}time span{display:none}header{gap:4px}
.intro{margin:22px 0;gap:10px}.intro p{font-size:13px}h1{font-size:35px}
.featured{gap:14px}.featured h2{font-size:27px}.featured .poster{width:38%}
.featured .theme{display:none}.featured .detail{padding:12px 10px 12px 0}
.actions{flex-wrap:wrap;gap:6px}.featured .open{display:none}.save{padding:8px;font-size:13px}
.heading{margin:32px 0 14px}.heading h2{font-size:32px}.search{width:100%}input{width:90%}
.filters{gap:5px;margin-bottom:14px}.filters button{padding:4px 9px;font-size:13px}
.grid{gap:10px}article{border-radius:14px}.tile .detail{padding:11px}.tile h3{font-size:26px}
.tile p{font-size:14px;overflow-wrap:anywhere}.tile .open{display:none}
.play{width:42px;height:42px}.element{font-size:11px}.duration{bottom:6px;right:6px}
}
"""

SCRIPT = """
const get=id=>document.getElementById(id), dialog=document.querySelector('dialog'), video=dialog.querySelector('video');
const normalize=s=>s.toLocaleLowerCase('tr-TR').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/ı/g,'i').trim();
let group='Tümü';
function apply(){
  let count=0;
  document.querySelectorAll('.tile').forEach(tile=>{
    const match=(group==='Tümü'||group===tile.dataset.group)&&normalize(tile.innerText||tile.textContent).includes(normalize(get('q').value));
    tile.hidden=!match;
    if(match) count++;
  });
  get('empty').hidden=!!count;
}
document.querySelectorAll('.filters button').forEach(btn=>btn.onclick=()=>{
  group=btn.textContent;
  document.querySelectorAll('.filters button').forEach(el=>el.setAttribute('aria-pressed',String(btn===el)));
  apply();
});
get('q').oninput=apply;
document.querySelectorAll('[data-play]').forEach(btn=>btn.onclick=()=>{
  const tile=btn.closest('article'), contents=tile.querySelector('template').content;
  const stem=tile.dataset.stem;
  get('title').textContent=tile.querySelector('h2,h3').textContent;
  get('summary').textContent=contents.querySelector('.info').textContent;
  get('caption').value=contents.querySelector('.caption').textContent;
  get('notice').textContent='';
  for(const ext of ['mp4','srt']){
    get(ext).href=stem+'.'+ext;
    get(ext).download=tile.querySelector('.save').download.replace('mp4',ext);
  }
  video.poster=stem+'.jpg';
  video.src=stem+'.mp4';
  dialog.showModal();
  dialog.scrollTop=0;
  video.play().catch(()=>{});
});
dialog.querySelector('.close').onclick=()=>dialog.close();
dialog.onclose=()=>{video.pause(); video.removeAttribute('src'); video.load();};
get('copy').onclick=async()=>{
  const text=get('caption');
  let done=false;
  try{await navigator.clipboard.writeText(text.value); done=true;}
  catch(e){text.focus();text.select();try{done=document.execCommand('copy');}catch(e){}}
  get('notice').textContent=done?'Metin kopyalandı.':'Seçili metni basılı tutup kopyala.';
};
"""
