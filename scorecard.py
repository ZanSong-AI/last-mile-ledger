"""Draw a GitHub-native snapshot directly from the reviewed SQLite views."""
from html import escape


def render(k, clinics, risk, directory):
    navy, slate, ink = '#102D38', '#526978', '#112F39'
    teal, rust, paper = '#0B756D', '#B6482C', '#F2F6F5'
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="700" viewBox="0 0 1160 700" role="img">',
         '<title>Illustrative medical supply network. November 2026 operations review.</title>',
         '<style>text{font-family:Inter,Arial,Helvetica,sans-serif;font-variant-numeric:tabular-nums}</style>']
    def rect(x,y,w,h,c,r=0):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')
    def label(x,y,value,size=18,c=ink,w=400,anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" font-weight="{w}" text-anchor="{anchor}">{escape(str(value))}</text>')
    rect(0,0,1160,700,paper,16)
    rect(0,0,1160,112,navy,16)
    rect(0,90,1160,22,navy)
    for i,h in enumerate([15,28,40]):
        rect(32+i*12,75-h,8,h,'#7DE3CA',2)
    label(86,48,'LAST MILE LEDGER',15,'#7DE3CA',700)
    label(84,83,'Supply operations review',32,'#FFFFFF',700)
    label(1125,48,'30 NOV 2026     /     SYNTHETIC DATA',16,'#B0DED8',700,'end')
    label(1125,81,'Central hub    ·    Four clinics    ·    All routes',19,'white',400,'end')
    lead=risk[0]
    rect(30,134,1100,79,'#FCE8DC',10)
    rect(30,134,6,79,rust,3)
    label(52,166,f"Review lot {lead['lot']} first",24,'#8D371F',700)
    label(52,195,f"{lead['on_hand']} cartons on hand  −  {lead['projected_use']} projected use  =  {lead['at_risk']} at risk before {lead['expiry']}.",19,'#76321C')
    label(1107,181,f"{lead['at_risk']/k['risk']:.0%} of exposure",22,rust,700,'end')
    cards=[
        ('On-time orders',f"{k['otd']:.1f}%",f"{k['on_time']} of {k['due']} due",ink),
        ('Order cycle',f"{k['cycle']:.1f} d",f"{k['closed']} complete",ink),
        ('Hub stock',f"{k['stock']:,}",'Cartons on hand',ink),
        ('Expiry risk',str(k['risk']),'Cartons at base rate',rust),
        ('Within band',f"{k['compliance']:.1f}%",f"{k['within']} of {k['known']} known",teal),
        ('Freight / order',f"${k['freight']:.2f}",'Closed orders only',ink)]
    for i,(title,value,note,color) in enumerate(cards):
        x=30+i*185
        rect(x,233,175,127,'white',9)
        label(x+15,261,title,17,slate,600)
        label(x+14,308,value,34,color,700)
        label(x+15,340,note,15,slate)
    for x in [30,590]:
        rect(x,380,540,254,'white',10)
    label(50,414,'Orders delivered in full by promise',21,ink,700)
    label(610,414,'Cartons at risk by lot',21,ink,700)
    for i,row in enumerate(clinics):
        y=454+i*41
        label(50,y,row['clinic'],18,ink,600)
        rect(144,y-14,217,14,'#E5EFEC',4)
        rect(144,y-14,217*row['on_time']/row['due'],14,teal,4)
        label(445,y,f"{row['otd_pct']:.1f}%",18,ink,700,'end')
        label(547,y,f"{row['on_time']} / {row['due']}",17,slate,400,'end')
    for i,row in enumerate(risk[:4]):
        y=454+i*41
        label(610,y,row['lot'],18,ink,600)
        rect(705,y-14,224,14,'#F6EAE5',4)
        rect(705,y-14,224*row['at_risk']/lead['at_risk'],14,rust,4)
        label(985,y,row['at_risk'],18,ink,700,'end')
        label(1107,y,f"{row['days_left']} d left",16,slate,400,'end')
    label(50,614,f"{k['open']} open orders still count in the denominator.",16,slate)
    label(610,614,'Earliest expiry first   ·   28-day demand window',16,slate)
    label(32,672,f"Cold-chain review     /     {k['known']-k['within']} flagged trips     ·     {k['cold']-k['known']} incomplete traces     ·     {k['coverage']}% coverage",18,navy,600)
    label(1125,672,'DEMO   /   01',14,slate,700,'end')
    (directory/'review.svg').write_text('\n'.join(svg+['</svg>'])+'\n',encoding='utf-8')
