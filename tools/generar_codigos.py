"""codigos.json y codigos-lista.json para caja-codigos.html: último número, huecos y tareas de cada serie. Lo llama generar_sitio.py"""
import json, re, collections, sys
CERRADAS = {'', 'CERR', 'SINCODIGO'}  # números sin letra y CERR (hoy CPA) ya no se usan en piezas nuevas
NOMBRE = {'DT':'Defensa trasera','DD':'Defensa delantera','DTI':'Defensa trasera inferior','DDI':'Defensa delantera inferior','PT':'Puerta trasera','PD':'Puerta delantera','R':'Refuerzo (delantero o trasero)','TA':'Tolva (tapa superior de radiador)','PCH':'Pechera (protector inferior)','CR':'Cover de radiador (deflector de aire)','FOM':'Absorbedor (foam)','CPA':'Cerradura','HA':'Halógena','CH':'Cover de halógena','VR':'Electroventilador (aspa, marco o completo)','MV':'Motor de ventilador','MPB':'Rejilla de parabrisas (cowl)','LTN':'Latón (panel trasero)','CDP':'Tapicería de puerta','TAPIZ':'Tapiz de baúl','LM':'Reflector de defensa trasera'}
ALIAS = {'HA':'faro antiniebla neblinero foco','CH':'tapa halogena rejilla','GF':'guardabarro fender','GFT':'guardabarro','FL':'moldura guardafango arco','TM':'bonete cofre','TB':'maletero cajuela compuerta','LD':'faro foco farol luz','LT':'stop mica luz calavera','RV':'espejo','VR':'abanico ventilador','MV':'motor abanico fan electroventilador','MPB':'moldura parabrisas cowl torpedo','CP':'guardapolvo','R':'barra impacto','TA':'tapa radiador','RB':'rolling board estribo pisadera','EDD':'extension','EDT':'extension','DA':'tanque agua reserva coolant wiper','MR':'marco frente','CPA':'chapa cierre','P':'persiana mascara','DT':'bumper','DD':'bumper','DDI':'bumper lip','DTI':'bumper','LTN':'baffle','CRO':'cromember cuna','VA':'cristal','COPA':'tapa rin','FLA':'filtro aire caja toma','MOFLE':'silenciador escape','CPF':'dashboard','KR':'cromo'}
def generar(prod):
    S, todos = collections.defaultdict(dict), {}
    for p in prod:
        c = p['codigo'] or ''
        lado = p.get('lado') if p.get('lado') in ('LH', 'RH') else ''
        todos[c] = [' '.join(x for x in [p['categoria'], p['marca'], p['modelo'], p['anio'], lado] if x), p['id'], int(bool(p.get('vendido')))]
        m = re.fullmatch(r'([A-Za-z]*)(\d+)', c)
        if m and m[1].upper() not in CERRADAS: S[m[1].upper()][int(m[2])] = p
    series = {}
    for k, v in S.items():
        mx = max(v); u = v[mx]; m = re.fullmatch(r'([A-Za-z]*)(\d+)', u['codigo'])
        cat = collections.Counter(p['categoria'] for p in v.values()).most_common(1)[0][0]
        series[k] = {'nombre': NOMBRE.get(k, cat), 'alias': (ALIAS.get(k, '') + ' ' + cat).strip(), 'pre': m[1], 'max': mx, 'ancho': len(m[2]), 'id': u['id'], 'ult': (u['marca'] + ' ' + u['modelo'] + ' ' + u['anio']).strip(),
                     'n': len(v), 'huecos': [i for i in range(1, mx + 1) if i not in v]}
    tareas = [t for t in json.load(open('tools/codigos_tareas.json', encoding='utf8')) if not (t['tipo'] == 'hueco' and t['codigo'] in todos)]
    for t in tareas:
        for a in ('mal', 'bien'):
            if t.get(a): t[a + 'Id'] = todos[t[a]][1]
    json.dump({'series': series, 'tareas': tareas}, open('codigos.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    json.dump(todos, open('codigos-lista.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('codigos.json:', len(series), 'series ·', sum(len(s['huecos']) for s in series.values()), 'huecos ·', len(tareas), 'tareas')
