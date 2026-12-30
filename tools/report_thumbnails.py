"""Standalone index illustrations. No scripts or inherited chart markup. Report 023 uses a local Three.js capture."""
from html import escape
from dcg_style import cell, thunk, defs, edge

ink, violet, teal, gold, rose = ('var(--ink)', 'var(--accent)', 'var(--teal)', 'var(--gold)', 'var(--rose)')
line, paper = 'var(--line)', 'var(--paper)'


def thumbnail(number):
    items = []
    add = items.append

    def text(x,y,value,size=14,color=ink,weight=550):
        add(f'<text x="{x}" y="{y}" fill="{color}" text-anchor="middle" font-size="{size}" font-weight="{weight}">{escape(str(value))}</text>')

    def path(d,c=ink,w=2,dash=''):
        add(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{dash or "none"}"/>')

    def rect(x,y,w,h,c,r=5,alpha=1):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" opacity="{alpha}"/>')

    def dot(x,y,r,c):
        add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')

    def card(x,y,w,h,c,label):
        rect(x,y,w,h,c,6,.13)
        text(x+w/2,y+h/2+5,label,15,c,650)

    def sequence(y,entries,c):
        for j,v in enumerate(entries):
            card(20+j*44,y,39,31,c if v is not None else line,'' if v is None else v)

    if number==42:
        for j,x in enumerate((47,95,143,191,239)):
            dot(x,34,10,rose if j<3 else violet)
            path(f'M{x} 46L{95 if j<3 else 216} 93',ink,2)
        card(42,93,106,39,rose,'Block A')
        card(163,93,106,39,violet,'Block B')
        text(150,165,'Publish once',16)
    elif number==41:
        for x,color,title in [(77,teal,'Direct'),(223,violet,'Standing')]:
            path(f'M{x-39} 104L{x} 55L{x+39} 104',ink)
            for dx in (-39,39): dot(x+dx,104,11,teal)
            dot(x,55,13,color)
            text(x,155,title,16,color)
        path('M205 30H241V78H205Z',violet,2)
    elif number==40:
        for x,y,c in [(150,31,ink),(82,81,rose),(218,81,teal)]:
            dx=68 if y==31 else 37
            path(f'M{x-dx} {y+50}L{x} {y}L{x+dx} {y+50}',c,3)
            dot(x,y,9,c)
        for x in (45,119,181,255): dot(x,131,8,rose if x==45 else teal)
        text(150,171,'One worker',16)
    elif number==39:
        for x in (76,224):
            path(f"M{x-43} 110L{x} 38L{x+43} 110",ink,2)
            dot(x,38,10,ink)
            dot(x-43,110,9,teal)
            dot(x+43,110,9,teal)
        path("M119 110L99 149M119 110L139 149",rose,3)
        path("M120 87Q150 57 180 87L170 84M180 87L177 77",rose,3)
        for x in (99,139): dot(x,149,8,rose)
    elif number==38:
        return '<img src="038/landscape.png" alt="" width="1148" height="340" style="display:block;width:100%;height:auto">'
    elif number==37:
        return ('<img src="037/art-sections.webp" alt="" width="1536" height="1024" '
                'style="display:block;width:100%;height:auto;border-radius:6px">')
    elif number==36:
        # Report 036, opening through edit 3200, sampled every 40 edits.
        text(150,26,'v9 · Hybrid Adapton',16)
        path('M28 42V146H272',line,1.5)
        path('M28.0 144.5L31.1 143.3L34.1 142.2L37.1 141.0L40.2 139.9L43.2 138.2L46.3 135.2L49.4 134.1L52.4 132.8L55.5 131.9L58.5 130.4L61.5 128.5L64.6 127.5L67.7 125.0L70.7 123.6L73.8 122.5L76.8 121.6L79.8 120.6L82.9 119.7L86.0 119.1L89.0 118.2L92.0 116.6L95.1 115.2L98.2 114.2L101.2 111.2L104.2 110.1L107.3 109.2L110.3 107.9L113.4 107.1L116.5 106.5L119.5 105.5L122.5 104.7L125.6 103.9L128.7 102.2L131.7 100.6L134.8 99.8L137.8 97.0L140.8 95.7L143.9 94.7L146.9 93.7L150.0 92.5L153.1 91.7L156.1 91.0L159.2 90.0L162.2 89.1L165.2 88.4L168.3 87.4L171.3 85.7L174.4 84.4L177.4 82.0L180.5 81.1L183.6 80.1L186.6 79.0L189.7 77.8L192.7 77.1L195.8 76.3L198.8 75.3L201.8 74.6L204.9 73.8L207.9 72.8L211.0 71.4L214.1 70.7L217.1 69.2L220.2 67.1L223.2 65.8L226.2 64.9L229.3 63.7L232.3 62.9L235.4 61.9L238.4 61.1L241.5 60.3L244.6 59.5L247.6 58.5L250.7 57.8L253.7 57.0L256.8 55.3L259.8 54.0L262.9 53.3L265.9 50.6L268.9 49.6L272.0 49.0',teal,3)
        path('M28.0 144.2L31.1 143.0L34.1 142.0L37.1 140.7L40.2 138.9L43.2 135.8L46.3 134.8L49.4 133.8L52.4 132.6L55.5 131.7L58.5 130.1L61.5 128.2L64.6 125.9L67.7 125.1L70.7 123.2L73.8 122.2L76.8 121.3L79.8 120.4L82.9 119.5L86.0 118.9L89.0 117.8L92.0 117.0L95.1 115.5L98.2 113.5L101.2 111.3L104.2 110.4L107.3 109.5L110.3 108.4L113.4 107.4L116.5 106.7L119.5 105.8L122.5 104.9L125.6 104.2L128.7 103.1L131.7 101.5L134.8 100.1L137.8 99.2L140.8 96.8L143.9 95.7L146.9 94.7L150.0 93.4L153.1 92.6L156.1 91.9L159.2 90.9L162.2 90.1L165.2 89.4L168.3 88.3L171.3 87.5L174.4 86.1L177.4 84.3L180.5 82.3L183.6 81.6L186.6 80.4L189.7 79.2L192.7 78.2L195.8 77.5L198.8 76.5L201.8 75.8L204.9 75.2L207.9 74.2L211.0 73.4L214.1 72.2L217.1 71.3L220.2 69.9L223.2 68.0L226.2 66.4L229.3 65.5L232.3 64.6L235.4 63.6L238.4 62.8L241.5 62.1L244.6 61.3L247.6 60.4L250.7 59.7L253.7 59.0L256.8 58.0L259.8 56.7L262.9 56.1L265.9 54.7L268.9 52.6L272.0 51.2',violet,2.5,'5 4')
        text(83,171,'Standing',14,teal)
        text(211,171,'JSI',14,violet)
    elif number==35:
        for j,(a,b,c) in enumerate([('Y','X',teal),('X','Y',violet)]):
            y=31+89*j
            card(31,y,54,38,c,a)
            card(215,y,54,38,c,b)
            path(f'M94 {y+19}H203m-10 -7l10 7 -10 7',c,3)
            text(150,y+10,'reads',13,c)
        text(150,99,'flip',15,ink)
    elif number==34:
        add(defs('repair34'))
        for x in (78,222):
            text(x,25,'Force' if x==78 else 'Stabilize',16)
            for i in (-1,1):
                u=x+i*32
                if x==78:
                    add(edge('repair34',x+i*6,65,u-i*5,101,'force','signaled' if i<0 else None))
                    add(thunk(u,112))
                else:
                    path(f'M{u} 100L{x+i*5} 65',violet,2)
                    rect(u-12,101,24,22,gold if i<0 else violet)
            if x==78: add(thunk(x,54,state='repair'))
            else: rect(x-12,43,24,22,violet)
            text(x,158,'1  2  3  4  6  7  8',15,teal)
    elif number==33:
        text(150,26,'Same leaves, different access',16,ink,650)
        for i in range(3):
            x=21+89*i
            card(x,44,80,34,violet,'leaf '+str(i))
            path(f'M{x+40} 85v19m-5 -6l5 6 5 -6',ink,1.8)
            card(x,111,80,33,teal,'['+str(i)+']')
        text(150,171,'Private slots',16,teal,650)
    elif number==32:
        text(150,31,'memo',20,violet)
        card(22,53,117,39,teal,'put')
        card(161,53,117,39,violet,'force')
        path('M81 96V106H219V96M150 106V123',ink,2)
        card(51,124,198,41,teal,'put + force')
    elif number==31:
        rect(0,0,300,190,'#0d2935',10)
        mint,amber,ice='#68e2c2','#ffb55d','#dfedf7'
        text(150,25,'One edit, same wiring',16,ice,700)
        for i in range(4):
            for j in range(4):
                for x,y in [(16,51),(221,51)]:
                    hot=i==1 and (x==221 or j==2)
                    rect(x+j*16,y+i*16,13,13,amber if hot else mint,2,1 if hot else .25)
            y=57+16*i
            path(f'M79 {y} H91 Q100 {y} 108 81 L126 81',amber if i==1 else mint,2)
            path(f'M174 81 H182 Q193 81 199 {y} H217',amber if i==1 else mint,2)
        for i in range(4):
            path(f'M{132+i*12} 131 V105',mint,2)
            for j in range(3):
                rect(127+i*12,131+j*12,10,10,mint,2,.55)
        rect(125,58,50,47,'#245065',9)
        text(150,89,'×',28,ice)
        text(47,139,'Edit A',14,amber)
        text(252,139,'Repair',14,amber)
        text(150,182,'Reuse B',12,mint)
    elif number==30:
        rect(0,0,300,190,'#102c36',10)
        for y,label,peer in [(19,'Rust','Salsa'),(105,'OCaml','Incremental')]:
            text(150,y+5,label,13,'#e0eee8',650)
            for x,name,c in [(72,'Adapton','#82dfc2'),(228,peer,'#ffb77e')]:
                rect(x-57,y+17,114,41,c,6,.16)
                text(x,y+43,name,16,c,650)
            path(f'M130 {y+37}h40','#b8d2cf')
            dot(150,y+37,5,'#e0eee8')
    elif number==29:
        rect(0,0,300,190,'#102532',9)
        for i in range(6):
            for j in range(6):
                x,y=150+20*(j-i),82+8*(i+j)
                c='#ffc66d' if i==3 else '#426879'
                add(f'<path d="M{x} {y}l18 7-18 7-18-7Z" fill="{c}"/>')
        for i in range(6):
            x,y=90+20*i,113+8*i
            path(f'M{x} {y}v-37L{100+62*(i//3)} 49L150 20','#70bfdf',2)
            dot(x,y-37,5,'#75c9ef')
        for x,y in [(100,49),(162,49),(150,20)]:
            dot(x,y,7,'#96ddfa')
    elif number==28:
        rect(16,12,268,166,teal,9,.09)
        for j,c in enumerate([rose,gold,teal]):
            dot(33+j*13,28,4,c)
        text(176,33,'js_of_ocaml',15)
        path('M16 44H284M38 60V159H263',line)
        path('M38 158L262 58',violet,3)
        path('M38 119L121 110L134 103L174 99L188 92L262 84',teal,4)
        dot(156,105,5,gold)
        text(78,79,'OCaml',14,ink)
        text(211,137,'JS',21,teal,700)
    elif number==27:
        for j,(name,k,end) in enumerate([('Reverse',2,17),('Sort',34,35),('Quad',4,20),('General',8,25)]):
            x,y=14+j%2*142,8+j//2*90
            rect(x,y,130,82,teal,6,.065)
            text(x+64,y+16,name+' · '+str(k),13)
            path(f'M{x+10} {y+73}l110 -49',violet,2)
            path(f'M{x+10} {y+73-(49-end)*k/128}L{x+120} {y+73-end}',teal,3)
            dot(x+10+110*k/128,y+73-49*k/128,4,gold)
    elif number==26:
        return '<img src="026/thumbnail.svg" width="1060" height="590" style="display:block;width:100%;height:auto" alt="">'
    elif number==25:
        return ('<img src="025/thumbnail.svg" width="877" height="605" '
                'style="display:block;width:100%;height:auto" alt="">')
    elif number==24:
        return ('<img src="024/points/thumbnail.svg" width="1000" height="890" '
                'style="display:block;width:100%;height:auto" alt="">')
    elif number==23:
        # Initial answer, pivot 4. Keep all five layers and the membership lines.
        return ('<img src="023/pivot-columns.jpg" width="600" height="650" '
                'style="display:block;width:100%;height:auto" alt="">')
    elif number==22:
        # Sustained crossings at 50K. The last two rows use eight names.
        rect(0,0,300,190,'#0c202d',9)
        mint='#85f1cf'
        text(69,20,'50K · CROSSING',12,mint,750)
        text(69,37,'edits to pull ahead',11,'#c0d7e1')
        for j,(w,h) in enumerate([(10,6),(10,10),(16,10)]):
            x=161+j*54
            add(f'<g transform="translate({x} 13)" stroke="#102b38" stroke-width=".65">'
                f'<path d="M0 -7L{w} -1 0 5 {-w} -1Z" fill="#ccf6ec"/>'
                f'<path d="M{-w} -1L0 5v{h}l{-w} -6Z" fill="#62d2bb"/>'
                f'<path d="M{w} -1L0 5v{h}l{w} -6Z" fill="#329499"/></g>')
            text(x,41,'K'+str(8+j),12,'#d5f2f5',700)
        icons=['M9 10H24Q29 10 29 15V18Q29 23 24 23H11M16 18L11 23L16 28',
               'M9 10L19 18L29 10M19 18V27M15 23L19 27L23 23',
               'M10 9H28V27H10ZM10 18H28M19 9V27M10 13H19M14 9V18',
               'M10 25V11H28V25M10 18H28M19 11V25',
               'M10 25L27 10M18 10H27V19']
        for i,(title,values) in enumerate([('Reverse',[8,2,2]),('mergeSort',[3,3,3]),
                                           ('Quadtree',[2,1,1]),('General',[4,2,1]),('Bespoke',[2,2,1])]):
            y=47+i*28
            add(f'<g transform="translate(0 {y-6})">')
            path(icons[i],['#fed481','#bfacff',mint,'#7acbfa','#ffa899'][i],2)
            add('</g>')
            add(f'<text x="39" y="{y+16}" fill="#e6f3fa" font-size="14" font-weight="550">{title}</text>')
            for j,v in enumerate(values):
                x=161+j*54
                c={1:mint,2:'#63bad8',3:'#aaa4ec',4:'#dda1cf',8:'#ffbe72'}[v]
                rect(x-23,y,46,23,c,6,.19)
                for k in range(v):
                    dot(x-15+4*(k%4),y+11.5+(0 if v<5 else -3+6*(k//4)),1.7,c)
                text(x+10,y+17,v,15,c,750)
    elif number==21:
        path('M22 125L139 25L276 125Z',teal,2)
        path('M22 125L54 63L139 25L226 54L276 125',gold,3)
        for x,y in [(102,97),(154,66),(172,110),(204,92)]: dot(x,y,3,ink)
        for x,y in [(22,125),(54,63),(139,25),(226,54),(276,125)]: dot(x,y,6,teal)
        for i,s in enumerate('ALPRB'):
            card(23+54*i,148,38,28,violet,s)
            if i<4: path(f'M{61+54*i} 162h16',ink)
    elif number==20:
        for y in range(5):
            for x in range(9):
                rect(17+30*x,22+30*y,26,26,gold if x==4 and y in (1,3) else line,4,.65 if x==4 else .32)
        path('M30 95H90V35H210V95H270',violet,4,'6 6')
        path('M30 95H270',teal,5)
        dot(30,95,10,teal)
        dot(270,95,10,rose)
        dot(150,95,11,paper)
        text(150,101,'+',20,teal)
    elif number==19:
        sequence(10,['X','A','B','C','D','E'],teal)
        card(20,10,39,31,violet,'X')
        path('M39 46V125H99m-7-7 7 7-7 7',violet,2.5)
        path('M110 55H275V178H110ZM192 55V178M110 116H275M234 55V116M192 85H275',teal,1.8)
        for x,y,v in [(128,81,'C'),(167,101,'E'),(211,73,'A'),(256,100,'D'),(222,155,'B')]:
            text(x,y,v,15,teal)
        card(128,132,39,31,violet,'X')
    elif number==18:
        rect(20,12,260,166,teal,5,.06)
        path('M20 12H280V178H20ZM150 12V178M20 95H280M85 12V95M20 54H150',teal,1.7)
        rect(20,115,260,24,gold,1,.15)
        path('M20 115H280M20 139H280',gold,2)
        for x,y,r in [(54,32,8),(111,74,11),(235,43,12),(54,156,9),(249,126,8)]:
            dot(x,y,r,violet)
        for y in [35,74,126,157]:
            dot(150,y,10,rose)
        path('M87 127H136',ink,2,'4 3')
        dot(86,127,5,ink)
        dot(86,127,2,paper)
    elif number==17:
        text(150,26,'Hazel · type checking',16,ink,650)
        card(13,48,116,36,violet,'let a = 1')
        card(171,48,116,36,rose,'let a = 1.5')
        path('M137 66h25l-6 -6m6 6l-6 6',ink)
        path('M71 84v25M229 84v25',ink)
        card(13,109,116,36,teal,'Int')
        card(171,109,116,36,gold,'Float')
        text(150,172,'Which uses change?',14,ink)
    elif number==16:
        add(defs('cover16'))
        for j in range(7):
            x=30+j*40
            add(edge('cover16',x,48,150+(j-3)*4,127,'get'))
            add(thunk(x,36,r=10))
        add(cell(150,139,s=12))
        text(150,176,'One shared input',15,teal)
    elif number==15:
        add(defs('cover15'))
        for i in range(3):
            y=25+i*49
            k='force' if i<2 else 'get'
            add(edge('cover15',44,y+10,44,y+38,k,'signaled'))
            add(edge('cover15',54,y,115,y,k))
            add(thunk(44,y,r=10))
            add(thunk(125,y,r=10) if i<2 else cell(125,y))
            for j in range(6):
                x=156+20*j
                rect(x,y-10,15,20,teal if j==0 else gold,3,.18)
                if j:
                    path(f'M{x+4} {y+4}l7 -8',gold)
                else:
                    dot(x+7.5,y,4,teal)
        add(cell(44,172,highlight_edit=True))
        text(212,170,'Obsolete readers',14,gold)
    elif number==14:
        for i,(caption,c,begin,end) in enumerate([('Build',violet,18,100),('Edit',gold,100,154),('Repair',teal,154,282)]):
            rect(begin,75,end-begin-3,37,c,4,.85)
            text((begin+end)/2,60,caption,15,c)
            path(f'M{begin} 124v8h{end-begin-3}v-8',c,1.6)
        text(150,162,'One edit cycle',14)
    elif number==13:
        for x,c,caption,points in [(18,rose,'Before','M0 26L113 4'),(166,teal,'After','M0 45L113 33')]:
            add(f'<g transform="translate({x},29)">')
            path('M0 0V99H114',line)
            path('M0 94L113 6',ink,2.4,'5 5')
            path(points,c,4)
            if c==teal:
                dot(73,37,7,c)
                dot(73,37,3,paper)
            text(57,128,caption,16,c)
            add('</g>')
    elif number==12:
        for i,v in enumerate([1,3,5,7,2,4,6,8]):
            card(17+i*32+(10 if i>=4 else 0),18,29,30,violet if i<4 else teal,v)
        path('M79 53V66L150 88L219 66V53M150 88V105',ink)
        for i in range(8):
            card(23+i*32,110,29,30,(violet if i%2==0 else teal) if i<3 else 'var(--muted)',i+1)
        path('M24 145v6h91v-6',gold,3)
        text(69,174,'Prefix',14,gold)
    elif number==11:
        names=['OCaml','Rust','Motoko','Python','TS','Julia','Swift','Scala','Racket','Elixir','Haskell']
        for j,name in enumerate(names):
            row,col=divmod(j,4)
            card(12+col*70+(35 if row==2 else 0),23+row*51,65,40,[teal,violet,gold][row],name)
    elif number==10:
        card(20,22,97,145,violet,'')
        for j in range(4):
            rect(35,37+j*33,66,18,violet,4,.7)
        path('M117 94H183M174 87L183 94L174 101',ink)
        path('M222 57L188 119M222 57L257 119',teal,3)
        for x,y in [(222,57),(188,119),(257,119)]:dot(x,y,13,teal)
        text(68,14,'AST',12,violet)
        text(224,158,'Trie',15,teal)
    elif number==9:
        rect(20,16,260,154,line,9)
        rect(24,43,252,123,paper)
        for j,c in enumerate([rose,gold,teal]):dot(35+14*j,30,4,c)
        for j in range(5):
            x=42+(j%3)*13
            if j==2:rect(31,99,234,20,gold,3,.2)
            rect(x,58+j*23,35,8,violet)
            rect(x+42,58+j*23,[90,120,42,107,66][j],8,gold if j==2 else teal)
    elif number==8:
        for i in range(32):
            for j in range(32):
                rect(17+4.6*i,20+4.6*j,3.6,3.6,rose if (i,j)==(31,31) else violet,.5,.95 if i==31 else .46)
        text(224,88,'1,024',31,violet,700)
        text(224,111,'summaries')
    elif number==7:
        sequence(23,[1,2,3,4,5,6],violet)
        text(150,83,'Insert',16,gold)
        path('M150 91V110M143 103L150 110L157 103',gold)
        sequence(121,[1,2,3,'+',4,'…'],teal)
        rect(152,121,39,31,gold,5,.32)
    elif number==6:
        for x,y,a,b in [(150,24,84,73),(150,24,216,73),(84,73,40,125),(84,73,124,125),(216,73,176,125),(216,73,260,125)]:
            path(f'M{x} {y}L{a} {b}',teal,2.5)
        for x,y in [(150,24),(84,73),(216,73)]:dot(x,y,11,teal)
        for i,x in enumerate([40,124,176,260]):card(x-19,115,38,32,violet if i!=1 else gold,['a','·','b','c'][i])
        text(124,169,'gap',14,gold)
    elif number==5:
        card(23,23,99,35,violet,'let x = 1')
        card(174,23,99,35,teal,'let x = 2')
        path('M135 127Q69 111 72 65',violet,2,'5 5')
        path('M161 127Q221 114 224 65M216 75L224 65L230 76',teal,3)
        card(106,132,88,34,teal,'x + x')
    elif number==4:
        for j,name in enumerate(['x','y']):
            y=23+89*j
            card(19,y,64,45,[violet,teal][j],'let '+name)
            for i in range(3):
                path(f'M{90+i*60} {y+22}h17',line)
                card(111+i*60,y+6,46,33,[violet,teal][j],name)
        text(52,99,'↓',21,gold)
    elif number==3:
        for j,(a,b) in enumerate([('x','Nat'),('flag','Bool'),('f','Nat → Bool')]):
            y=24+j*50
            card(29,y,76,37,violet,a)
            path(f'M113 {y+18}H143M137 {y+12}l6 6 -6 6',ink)
            card(152,y,117,37,teal,b)
    elif number==2:
        path('M150 42L73 98M150 42L227 98',ink,2)
        card(119,14,62,42,violet,'+')
        for x,v in [(73,'x'),(227,'1')]:
            card(x-36,91,72,38,teal,v)
            text(x,153,'Nat',17,teal)
    elif number==1:
        path('M31 16V157H279',ink,1.6)
        path('M32 154L269 20',rose,3.5)
        path('M32 87L269 67',teal,3.5)
        dot(171,75,8,ink)
        dot(171,75,4,paper)
        text(89,69,'Incremental',14,teal)
        text(209,28,'Fresh',14,rose)
        text(150,180,'Edits')
    else:
        raise ValueError(f'Missing index illustration for report {number}')
    return '<svg viewBox="0 0 300 190" aria-hidden="true">'+''.join(items)+'</svg>'
