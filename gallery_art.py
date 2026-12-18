"""Original schematic artwork for AUTO STORE. No third-party images or fonts.
Run python3 gallery_art.py before build.py when revising the diagrams.
Coordinates use a 400 by 320 canvas. Insets reference the same drawing.
"""
from pathlib import Path
import json
from html import escape

ink, slate, blue, sky, white, gold, mint = '#152c50','#526883','#2361d6','#aedaff','#f8fcff','#ffb84b','#51d4c0'
navy, denim, ice = 'url(#navy)', 'url(#denim)', 'url(#ice)'


def path(d, fill='none', stroke=ink, w=4):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>'


def box(x,y,w,h,c=navy,r=9,stroke=ink):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" stroke="{stroke}" stroke-width="4"/>'


def oval(x,y,r,c,ry=None,stroke=ink):
    return f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{ry or r}" fill="{c}" stroke="{stroke}" stroke-width="4"/>'


def group(shape, transform):
    return f'<g transform="{transform}">{shape}</g>'


def place(shape,x,y,k=1,a=0):
    return group(shape,f'translate({x} {y}) rotate({a}) scale({k}) translate(-200 -160)')


def lines(ds,c=sky,w=3):
    return path(' '.join(ds),'none',c,w)


def ticks(x,y,n,dx,dy,length):
    return lines([f'M{x+i*dx} {y+i*dy}h{length}' for i in range(n)])


# Pale, secondary context drawings keep the selected accessory in focus.
glass = path('M22 182L66 68Q70 54 94 54H300Q327 54 334 73L378 182Z',ice,slate)
dash = glass+box(8,179,384,112,slate,21)+box(114,196,172,78,navy)+ticks(132,213,4,0,13,135)
head = box(152,55,12,73,slate)+box(236,55,12,73,slate)+box(125,12,150,73,navy,22)
seat = head+path('M62 316L84 146Q89 103 130 103H270Q311 103 316 146L338 316',ice,slate)+lines(['M124 123L107 316M276 123L293 316'],slate)
trunk = glass+path('M14 289L43 141H357L386 289Z',slate)+box(13,263,374,37,navy)+lines(['M35 280H365'],sky)
road = path('M6 320L167 111H233L394 320',slate,slate)+lines(['M200 138V172M200 209V283'],white,9)
car = glass+box(35,206,64,83,ink)+box(301,206,64,83,ink)+box(14,166,372,88,denim,27)+box(40,190,65,25,white)+box(295,190,65,25,white)+box(128,206,144,31,navy)
wheel = oval(200,160,142,navy)+oval(200,160,110,ice)+''.join(group(path('M186 136L166 68Q200 56 234 68L214 136Z',slate),f'rotate({a} 200 160)') for a in range(0,360,60))+oval(200,160,26,sky)
desk = box(18,42,364,240,ice,24,slate)+lines(['M32 91H368M32 239H368'],slate)
paper = box(134,81,132,158,white,6)+box(149,102,40,39,sky)+ticks(147,158,5,0,13,104)
bag = path('M112 236L132 126H268L288 236Z',gold)+path('M163 137C163 39 237 39 237 137','none',ink,9)
phone = box(151,65,98,190,navy,17)+box(159,74,82,172,ice,11)+lines(['M188 84H212'],ink,6)
cup = path('M144 93H256L238 241H162Z',denim)+box(138,76,124,22,slate)+lines(['M157 134H243M163 203H237'],sky,6)
spark = path('M200 85L216 143L270 160L216 177L200 235L184 177L130 160L184 143Z',gold,white)
blanket = box(90,103,220,133,denim,18)+box(90,84,220,123,ice,18)+lines(['M102 175H295M102 158H295M135 89V201M152 89V201'],blue,6)
cable = ''.join(oval(200,y,76,'none',44,blue) for y in [151,161,171])+path('M138 197L99 227M266 130L302 97','none',ink,7)+box(81,219,32,20,white,4)+box(288,80,32,20,white,4)
items = {}


def add(key, shape, detail, focus, usage, background, location, extra=''):
    items[key]=(shape, detail, focus, usage, background, location, extra)


mount = box(181,135,38,94,slate)+oval(200,227,70,navy,15)+box(115,127,170,52,denim)
clamps = box(135,121,28,69,navy)+box(237,121,28,69,navy)
add('supporto-lisen',mount+place(phone,200,143,.88)+clamps,'Ingombro laterale del telefono',(240,155),'Verifica la visuale dal posto di guida',dash,(200,141,.79))
add('supporto-mohard',mount+place(phone,200,141,.93,90)+box(97,112,24,56,navy)+box(279,112,24,56,navy),'Spazio ai lati dello smartphone',(282,139),'Controlla lo spazio per il cavo',dash,(198,129,.86),path('M285 129Q330 129 321 212T361 270','none',gold,6))
gap = box(85,138,228,48,navy,23)+lines(['M106 151H291'],sky)+oval(257,164,24,slate,11)
add('gap-filler',gap,'Profilo del riempitivo',(147,158),'Spazio tra sedile e console',box(15,26,204,271,ice,34)+box(247,26,131,271,slate,16),(232,160,1,90))
crate = path('M81 115L132 77H316L277 115Z',slate)+path('M277 115L316 77V198L277 239Z',navy)+lines(['M179 114L221 78'],sky,6)
front = box(81,115,196,124,navy,4)+box(99,151,75,71,denim,3)+box(183,151,75,71,denim,3)+box(157,124,46,11,sky,5)
add('organizer-athlon',crate+front,'Separazione tra gli spazi',(196,112),'Borse separate nel bagagliaio',trunk,(203,192,.76),place(place(bag,150,65,.51)+place(bag,236,69,.47)+front,203,192,.76))
panel = box(113,60,174,204,navy,12)+box(129,77,142,79,slate)+box(129,173,65,76,denim)+box(206,173,65,76,denim)+lines(['M136 187H186M214 187H263'])
add('organizer-einesin',panel,'Apertura delle tasche',(200,190),'Sul retro dello schienale',seat,(200,201,.92))
folder = path('M200 98Q151 76 87 91V233Q148 216 200 238Q253 216 313 233V91Q251 76 200 98Z',navy)+lines(['M200 101V226'],sky)+box(104,114,81,79,ice,4)+box(215,114,81,79,ice,4)+ticks(116,137,3,0,13,55)
add('portadocumenti-pubblimania',folder,'Piega centrale e due ante',(200,167),'Documenti nel vano portaoggetti',desk+place(paper,110,141,.8,-11),(240,178,.9,8))
hook = path('M166 132C108 57 248 27 220 126L193 206C178 253 265 267 267 200','none',ink,33)+path('M165 124C123 60 239 40 214 122L188 204C178 246 250 260 259 211','none',slate,9)
add('ganci-uraqt',hook,'Curva di appoggio',(220,232),'Una borsa leggera dietro il sedile',seat+place(bag,166,223,.83),(153,115,.59))
charger = box(176,162,48,87,slate)+box(188,236,24,28,ice)+path('M139 94H261L240 181H160Z',navy)+oval(200,95,61,denim,28)+box(175,85,50,19,ink,3)+lines(['M181 97H219'],white)
add('caricatore-belkin',charger,'Ingresso per il cavo USB',(200,97),'Ricarica dalla presa dell’auto',desk+place(phone,304,159,.88),(115,166,.87),path('M115 111C95 10 211 25 202 149S299 298 304 244','none',gold,6))
bottle = box(173,72,54,34,navy)+box(155,101,90,146,ice,18)+box(156,141,88,66,denim,5)+oval(200,175,15,white)
kit = place(bottle,147,157)+place(bottle,252,167,.89)
add('kit-furniture-clinic',kit,'Due prodotti per la cura della pelle',(198,165),'Prova prima su una zona nascosta',seat,(129,207,.76),place(blanket,278,227,.52,-8))
cloth = ''.join(place(box(101,111,198,100,c,9)+lines(['M112 123H287V197'],white,2),200,y,1,a) for y,c,a in [(193,blue,0),(160,mint,4),(128,gold,-5)])
add('panni-mr-siga',cloth,'Bordi dei panni sovrapposti',(262,154),'Separa i panni per vetri e cruscotto',dash,(110,199,.65),place(box(152,109,96,102,mint),281,116,.87,20))
vac = path('M68 211L164 119L233 176L155 218Z',ice)+path('M149 132L229 95Q315 55 330 120L293 171L218 192Z',denim)+path('M234 114Q302 76 306 118L283 137Z',white)+path('M58 207L106 183L115 217H58Z',navy)
add('aspirapolvere-severin',vac,'Bocchetta di aspirazione',(105,198),'Briciole sulla seduta',seat,(219,182,.91),''.join(oval(x,y,4,gold,stroke=gold) for x,y in [(74,232),(53,241),(105,250),(92,237)]))
brush = box(171,129,58,136,navy,25)+box(148,53,104,134,denim,46)+ticks(158,86,8,0,10,84)
add('spazzola-uraqt',brush,'Zona rivestita in microfibra',(188,104),'Pulizia tra le razze',wheel,(281,211,.85,-42))
mat = path('M104 251L129 69H235L258 112H290L306 251Z',navy)+path('M120 237L142 86H225L248 127H276L289 237Z',slate)+ticks(148,140,7,0,13,115)
add('tappetini-mokka',mat,'Bordo rialzato',(268,226),'Verifica il profilo del vano piedi',desk,(200,163,1.12))
cushion = path('M124 66Q200 91 276 66L262 176Q200 154 138 176Z',denim)+path('M132 187H268L317 235Q200 270 83 235Z',navy)+lines(['M152 106Q200 117 248 106M125 228H269'])
add('cuscino-fortem',cushion,'Punti di appoggio lombare',(198,131),'Supporto lombare e seduta',seat,(200,203,.95))
screen = path('M77 224L109 92H291L323 224Z',ice)+lines([f'M{x} 104l-20 108' for x in range(144,294,34)],white,6)
add('copertura-simpeak',screen,'Profilo della copertura',(110,169),'Protezione su auto parcheggiata',car,(200,115,.88))
shade = path('M87 208V120Q87 90 117 90H233Q258 90 276 120L317 208Z',navy)+lines([f'M{x} 110v82' for x in range(107,259,10)],slate,2)
add('parasole-laterali',shade,'Superficie schermante',(195,151),'Sul finestrino laterale posteriore',box(34,44,332,240,ice,24)+box(53,64,291,157,sky,17)+box(74,240,75,13,slate),(192,148,1.12))
cover = box(132,57,136,123,navy,26)+path('M133 175H267L295 243H105Z',navy)+lines(['M158 73V161L140 224M242 73V161L260 224'],sky)
add('coprisedili-lampa-54503',cover,'Raccordo tra schienale e seduta',(201,177),'Verifica la forma del sedile anteriore',seat,(200,209,1.06))
holder = path('M111 119L131 228Q200 258 269 228L289 119Z',navy)+oval(200,120,89,denim,43)+oval(200,120,67,ink,29)
add('portabicchieri-aggiuntivo',holder,'Diametro interno da verificare',(199,120),'Confronta la base del bicchiere',desk,(200,210,.72),place(cup,200,117,.77))
vest = path('M99 252V141Q144 131 125 72L167 57L200 122L233 57L275 72Q256 131 301 141V252Z',gold)+lines(['M103 173H297M103 211H297'],white,13)+lines(['M200 122V250'],ink)
add('giubbotto-alta-visibilita',vest,'Fasce ad alta visibilità, schema',(182,189),'Da tenere a portata di mano',seat,(203,205,.84))
triangle = path('M200 57L312 231H88Z','none',ink,29)+path('M200 57L312 231H88Z','none','#ef564f',21)
add('triangolo-ljhome',triangle,'Profilo del segnale',(200,85),'Segnalazione di un veicolo fermo',road+place(car,228,103,.36),(127,236,.68))
torch = box(170,118,60,146,navy,16)+path('M152 85H248L231 151H169Z',denim)+oval(200,86,48,ice,19)+ticks(182,196,4,0,12,36)
add('torcia-led-amazon-basics',torch,'Vista della lente',(200,88),'Illuminazione del bagagliaio in sosta',trunk+path('M143 180L320 93V240Z','#fff4bd',gold),(106,178,.72,90))
hammer = box(182,99,36,162,gold,13)+path('M104 101L154 73H260L292 101L260 129H154Z',navy)+box(174,72,52,59,gold)
add('martelletto-emergenza',hammer,'Profilo della testa',(145,102),'Verifica il tipo di vetro laterale',box(45,39,310,234,ice,28)+box(67,58,266,160,sky),(192,171,.83,-29))
gauge = path('M156 169Q77 251 223 251T294 135','none',ink,14)+box(270,114,35,32,slate)+oval(176,130,81,navy)+oval(176,130,68,white)+''.join(group(lines(['M176 72V84'],blue,4),f'rotate({a} 176 130)') for a in range(-120,121,30))+lines(['M176 130L211 99'],ink,7)+oval(176,130,8,gold)
add('manometro-jaco-elitepro',gauge,'Lettura del quadrante, senza valori',(176,118),'Controllo della pressione a freddo',place(wheel,248,160,.97),(131,182,.72))
cooler = box(98,100,204,145,denim,17)+box(91,85,218,44,white,12)+path('M126 158V67H274V158','none',ink,11)
add('contenitore-termico-coleman',cooler,'Bordo del coperchio',(266,109),'Trasporto di bevande durante le soste',trunk,(162,177,.9),place(cup,299,200,.62))
tablet = box(81,80,238,160,navy,15)+box(94,93,212,134,ice,6)+path('M184 132L229 160L184 188Z',blue,blue)+box(70,130,25,60,ink)+box(305,130,25,60,ink)
add('supporto-tablet-uniwit',tablet,'Punto di appoggio laterale',(307,156),'Schermo verso i passeggeri posteriori',seat,(200,153,.91))
add('coperta-pavilia',blanket,'Bordo del tessuto ripiegato',(121,179),'Coperta ripiegata nel bagagliaio',trunk,(181,205,.85,-6))
pouch = box(89,81,222,160,navy,29)+box(103,95,194,132,ice,21)+place(cable,197,155,.74)
add('borsa-portacavi-got-bag',pouch,'Cavo raccolto nella custodia',(215,165),'Organizza i cavi prima del viaggio',desk+place(phone,305,158,.8),(142,186,.89,-12))
wallet = box(87,84,226,157,denim,15)+place(paper,182,135,.91,-8)+place(paper,235,144,.78,11)+box(87,152,226,89,navy)+lines(['M103 168H297'])
add('organizer-documenti-vanfn',wallet,'Accesso ai documenti',(220,148),'Biglietti e documenti in viaggio',desk+place(paper,112,135,.89,-9),(230,180,.86,8))

gradients = ''.join(f'<linearGradient id="{name}" x2="0.8" y2="1"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
                    for name,a,b in [('ice',white,sky),('navy',slate,ink),('denim','#499fff',blue)])


def drawings(shape, detail, focus, usage, background, location, extra):
    x,y = focus
    yield ('Vista obliqua', oval(200,263,118,'#dae6f7',14,'none')+
           group(shape,'translate(200 160) skewY(-10) scale(.95 .93) translate(-200 -160)'))
    zoom = group(shape,f'translate(200 160) scale(1.85) translate({-x} {-y})')
    yield (detail, f'<g clip-path="url(#lens)">{zoom}</g>'+oval(200,160,140,'none',stroke=blue))
    yield (usage, f'<g opacity=".56">{background}</g>'+place(shape,*location)+extra)


if __name__ == '__main__':
    captions = {}
    for product in json.loads(Path('source/catalog.json').read_text()):
        key = product['id']
        captions[key] = []
        for i,(title,art) in enumerate(drawings(*items[key]),2):
            captions[key].append(title)
            svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 320" stroke-linejoin="round" stroke-linecap="round">
<title>Illustrazione generata indicativa · {escape(product['title'])} · {escape(title)}</title>
<defs>{gradients}<clipPath id="lens"><circle cx="200" cy="160" r="140"/></clipPath></defs>
<rect width="400" height="320" rx="22" fill="#f2f7ff"/>
{art}
</svg>'''
            Path(f'assets/{key}-view{i}.svg').write_text(svg+'\n')
    Path('source/gallery.json').write_text(json.dumps(captions,ensure_ascii=False,indent=2)+'\n')
