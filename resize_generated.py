import re
import csv,json,base64
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.basemap import Basemap
p=Path('/mnt/data'); geo=json.load(open(p/'belgium-regions.txt',encoding='utf-8'));rows=list(csv.DictReader(open(p/'industrie_vlaanderen_brongegevens.csv',encoding='utf-8-sig')))
def classify(r):
 n=r['onderneming'].lower();u=r['bron_URL'].lower()
 if '/10-manufacture-of-food' in u:return 'Voeding'
 if '/20-manufacture-of-chemicals' in u:return 'Chemie'
 if '/28-manufacture-of-machinery' in u:return 'Machinebouw'
 patterns=[('Voeding', 'friesland|callebaut|lotus|agristo|westvlees|cargill|la lorraine|plukon|farm frites|limelco|brouwerij|poppies|bakkerij|biscuiterie|cerelia|westfro|begro|food|zuivel|milcobel|puratos|vandemoortele|greenyard|aviko|bonduelle|danone|ter beke|what.s cooking|develey|soubry|aroma|dairy|meat|chocolate|vlees|suiker'), ('Farmacie & biotech', 'janssen|organon|pfizer|ucb|gsk|terumo|pharma|biotech|biocartis|genzyme|sanofi'), ('Chemie', 'basf|evonik|covestro|vynova|soudal|omnichem|solvay|ineos|lanxess|borealis|prayon|taminco|eastman|chemic|3m|nitto|kaneka|recticel|sioen|tessenderlo|agfa'), ('Staal & metalen', 'arcelor|aurubis|bekaert|nyrstar|aluminium|steel|metal|inox|umicore|voestalpine|sidmar'), ('Voertuigen', 'volvo|daf trucks|audi|toyota|automo|van hool'), ('Machinebouw', 'atlas copco|picanol|cnh|stow|daikin|barco|vandewiele|machine|equipment|packo|tvh|komatsu'), ('Elektronica & medisch', 'melexis|nokia|siemens healthcare|ge healthcare|electronics|microelectron|imec'), ('Textiel & kleding', 'textiel|beaulieu|balta|unilin|mohawk|tarkett|modulyss|lano|deslee'), ('Papier & verpakking', 'papier|paper|carton|packaging|smurfit|stora enso|sonoco'), ('Bouwmaterialen', 'cement|glas|glass|steen|brick|etex|gyproc|wienerberger'), ('Raffinage & energie', 'exxon|totalenergies refinery|refiner|petroleum')]
 for cat,pat in patterns:
  if re.search(pat,n):return cat
 return 'Overige / niet bepaald'
colors={'Voeding': '#e69f00', 'Chemie': '#8e44ad', 'Staal & metalen': '#555d66', 'Farmacie & biotech': '#d55e00', 'Voertuigen': '#0072b2', 'Machinebouw': '#009e73', 'Elektronica & medisch': '#56b4e9', 'Textiel & kleding': '#cc79a7', 'Papier & verpakking': '#8c704d', 'Bouwmaterialen': '#b49b43', 'Raffinage & energie': '#c44e52', 'Overige / niet bepaald': '#9da3a8'}
for r in rows:r["sector_indicatief"]=classify(r)
fig,ax=plt.subplots(figsize=(14,9),dpi=150)
def bubble_size(v):
 return 18+2.2*float(v)**0.5
m=Basemap(projection='merc',llcrnrlon=2.3,llcrnrlat=49.85,urcrnrlon=6.6,urcrnrlat=51.65,resolution='i',ax=ax)
m.drawmapboundary(fill_color='#e8f3f8');m.fillcontinents(color='#f4f5f0',lake_color='#e8f3f8');m.drawcoastlines(color='#8aa5b2',linewidth=.6)
# Exact supplied province polygons: outlines only, so no invented borders.
for feature in geo['features']:
 name=feature['properties']['name']
 for polygon in feature['geometry']['coordinates']:
  for ring in polygon:
   x,y=m([pt[0] for pt in ring],[pt[1] for pt in ring]);ax.plot(x,y,color='#3b5361',lw=1.05,zorder=3)
# Distinct Belgium outline
m.drawcountries(color='#263e4e',linewidth=1.7,zorder=4)
for prov,color in colors.items():
 rr=[r for r in rows if r['sector_indicatief']==prov]
 if not rr:continue
 x,y=m([float(r['longitude_benadering_gemeente']) for r in rr],[float(r['latitude_benadering_gemeente']) for r in rr]);ax.scatter(x,y,s=[bubble_size(r['VTE_onderneming']) for r in rr],color=color,alpha=.78,edgecolors='white',linewidths=.6,label=f'{prov} ({len(rr)})',zorder=6)
for name,lon,lat in [('Brugge',3.22,51.21),('Gent',3.73,51.05),('Antwerpen',4.40,51.22),('Leuven',4.70,50.88),('Hasselt',5.34,50.93),('Brussel',4.35,50.85)]:
 x,y=m(lon,lat);ax.text(x,y,name,fontsize=8,ha='left',va='bottom',color='#203a4a',zorder=7)
sector_legend=ax.legend(loc='lower left',fontsize=7,framealpha=.95,ncol=2,title='Sector (kleur)')
ax.add_artist(sector_legend)
from matplotlib.lines import Line2D
levels=[100,500,2000,5000]
handles=[ax.scatter([],[],s=bubble_size(v),facecolors='#a6adb4',edgecolors='white',label=f'{v:,} VTE'.replace(',','.')) for v in levels]
ax.legend(handles=handles,loc='lower right',title='Ondernemingsgrootte',fontsize=8,framealpha=.95,scatterpoints=1,labelspacing=1.2)
ax.set_title('131 ondernemingen | kleur = sector, bolgrootte = VTE',fontsize=15,pad=15)
fig.tight_layout();img=p/'industrie_vlaanderen_sector_en_werknemers.png';fig.savefig(img,bbox_inches='tight');plt.close(fig)
old=(p/'industrie_vlaanderen_belgie_met_bedrijven.html').read_text(encoding='utf-8')
start=old.index('data:image/png;base64,')+len('data:image/png;base64,');end=old.index('"',start)
encoded=base64.b64encode(img.read_bytes()).decode('ascii')
old=old[:start]+encoded+old[end:]
old=old.replace('Dit is een geografische kaart van België met landsgrenzen en kustlijn.','Dit is een geografische kaart van België met provinciegrenzen uit het aangeleverde GeoJSON-bestand.')
old=old.replace('De kleuren onderscheiden de provincies.','De dunne donkere lijnen tonen de provinciegrenzen. De kleuren onderscheiden industrietakken; sectorindeling is indicatief en niet voor elke onderneming met een individuele NACE-code bevestigd.')
old=old.replace('Controleerbare jaarrekeninggegevens, boekjaren 2023-2026','Controleerbare jaarrekeninggegevens, boekjaren 2023-2026')
old=old.replace('geen SVG of JavaScript','geen SVG of JavaScript')
old=old.replace('</main>','<p><small>Provinciegrenzen: aangeleverd bestand belgium-regions.txt, gebaseerd op Natural Earth. Grenzen zijn gegeneraliseerd en niet geschikt voor juridische grensbepaling.</small></p></main>')
old=old.replace('</main>', '<p><small>Sectorcategorieën zijn indicatief op basis van bedrijfsnaam en beschikbare sectorbron. Grijze punten zijn niet nader bepaald. Exacte NACE-code per vestiging is niet gevalideerd.</small></p></main>')
old=old.replace('</main>', '<p><small>Boloppervlakte groeit met het aantal VTE (niet de diameter). De aantallen zijn ondernemings-VTE, niet noodzakelijk de werknemers op de aangeduide productiesite. Samenvallende gemeentepunten kunnen elkaar overlappen.</small></p></main>')
out=p/'industrie_vlaanderen_sector_en_werknemers.html';out.write_text(old,encoding='utf-8')
print(img,out,len(rows),out.stat().st_size)
