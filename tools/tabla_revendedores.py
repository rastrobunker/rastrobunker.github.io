"""Imagen de puestos para el grupo de revendedores: SOLO lugares, sin montos, cantidades ni barras (con barras se puede calcular lo de los demás).
Uso: python3 tools/tabla_revendedores.py salida.png "Diciembre" "Frase de arriba" "Frase de abajo" Nombre1 Nombre2 ..."""
import sys,base64,html
from playwright.sync_api import sync_playwright
out,mes,sub,pie,*N=sys.argv[1:]
logo=base64.b64encode(open('pub/logo-mp.png','rb').read()).decode();e=html.escape
pod=[(1,'1'),(0,'0'),(2,'2')]
def placa(i,cl):return f'<div class="pl {cl}"><i></i><i></i><small>{i+1}º LUGAR</small><b>{e(N[i])}</b></div>'
h=f'''<meta charset="utf-8"><style>*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1350px;background:#141416;color:#fff;font-family:Montserrat,Poppins,sans-serif;display:flex;flex-direction:column;padding:56px 60px 48px;gap:26px}}
header{{display:flex;align-items:center;gap:28px}}header img{{width:132px}}h1{{font-size:74px;font-weight:900;line-height:.98;letter-spacing:-2px}}h1 em{{font-style:normal;color:#ff3b43}}.s{{font-size:29px;font-weight:600;color:#cfcac2;line-height:1.35}}
.pl{{position:relative;background:#f6f3ec;color:#141416;border-radius:22px;border:6px solid #141416;outline:5px solid #f6f3ec;text-align:center;display:flex;flex-direction:column;justify-content:center}}
.pl i{{position:absolute;top:16px;width:20px;height:20px;border-radius:50%;background:#141416}}.pl i:first-child{{left:20px}}.pl i:nth-child(2){{right:20px}}.pl small{{font-weight:800;letter-spacing:3px}}.pl b{{font-weight:900;letter-spacing:-1px;line-height:1.05}}
.uno{{height:236px;background:#ffc629;outline-color:#ffc629}}.uno small{{font-size:32px}}.uno b{{font-size:104px}}
.dos{{display:grid;grid-template-columns:1fr 1fr;gap:26px}}.dos .pl{{height:166px}}.dos small{{font-size:24px}}.dos b{{font-size:58px}}
.r{{flex:1;display:flex;flex-direction:column;gap:12px}}.f{{flex:1;max-height:88px;display:flex;align-items:center;gap:26px;background:#232327;border-radius:16px;padding:0 30px}}.f u{{text-decoration:none;font-size:44px;font-weight:900;color:#ff3b43;width:84px}}.f b{{font-size:42px;font-weight:800}}
footer{{background:#e3262e;border-radius:18px;padding:24px 30px;font-size:32px;font-weight:800;line-height:1.3;text-align:center}}</style>
<header><img src="data:image/png;base64,{logo}"><div><h1>Tabla de<br><em>{e(mes)}</em></h1></div></header><div class="s">{e(sub)}</div>
{placa(0,'uno')}<div class="dos">{placa(1,'')}{placa(2,'')}</div><div class="r">{''.join(f'<div class="f"><u>{i+1}º</u><b>{e(n)}</b></div>' for i,n in enumerate(N) if i>2)}</div><footer>{e(pie)}</footer>'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);g=b.new_page(viewport={'width':1080,'height':1350});g.set_content(h);g.wait_for_timeout(500);print('alto',g.evaluate('document.documentElement.scrollHeight'));g.screenshot(path=out);b.close()
