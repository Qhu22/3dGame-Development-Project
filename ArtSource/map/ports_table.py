# id, ko, nation(1530), kit, size, hill, (lat,lon) override or None -> taken from the reviewed table by Korean name
T='''lisbon|리스본|POR|iberian|3|0.8
seville|세비야|ESP|iberian|3|0.05
cadiz|카디스|ESP|iberian|2|0.1
coruna|라코루냐|ESP|iberian|1|0.3
bilbao|빌바오|ESP|iberian|2|0.5
funchal|푼샬|POR|iberian|1|0.9
laspalmas|라스팔마스|ESP|iberian|1|0.6
angra|앙그라|POR|iberian|1|0.7
safi|사피|POR|maghreb|1|0.4
ceuta|세우타|POR|iberian|1|0.5
oran|오랑|ESP|maghreb|1|0.5
algiers|알제|ALG|maghreb|3|0.9
tunis|튀니스|HAF|maghreb|3|0.2
tripoli|트리폴리|KNI|maghreb|2|0.1
valencia|발렌시아|ESP|iberian|2|0.05
barcelona|바르셀로나|ESP|iberian|3|0.2
palma|팔마|ESP|iberian|2|0.2
marseille|마르세유|FRA|french|2|0.4
genoa|제노바|GEN|italian|3|0.9
naples|나폴리|ESP|italian|3|0.5
palermo|팔레르모|ESP|italian|2|0.1
messina|메시나|ESP|italian|2|0.5
cagliari|칼리아리|ESP|italian|1|0.6
bordeaux|보르도|FRA|french|2|0.05
larochelle|라로셸|FRA|french|2|0.05
rouen|루앙|FRA|french|2|0.2
london|런던|ENG|english|3|0.05
bristol|브리스틀|ENG|english|2|0.3
leith|리스|SCO|english|1|0.4
dublin|더블린|ENG|english|1|0.1
antwerp|안트베르펜|NED|hanse|3|0
amsterdam|암스테르담|NED|hanse|2|0
hamburg|함부르크|HAN|hanse|3|0.05
bergen|베르겐|DEN|nordic|2|0.9
hafnarfjordur|하프나르피외르뒤르|DEN|nordic|1|0.3
copenhagen|코펜하겐|DEN|hanse|2|0
lubeck|뤼베크|HAN|hanse|3|0.05
stockholm|스톡홀름|SWE|nordic|2|0.3
visby|비스뷔|DEN|hanse|1|0.3
danzig|단치히|POL|hanse|3|0
riga|리가|LIV|hanse|2|0
reval|레발(탈린)|LIV|hanse|2|0.4
ancona|안코나|PAP|italian|1|0.6
venice|베네치아|VEN|italian|3|0
ragusa|라구사|RAG|italian|2|0.5
corfu|코르푸|VEN|aegean|1|0.4
birgu|비르구(몰타)|KNI|aegean|2|0.3
modon|모돈|OTT|aegean|1|0.2
candia|칸디아|VEN|aegean|2|0.2
salonica|살로니카|OTT|ottoman|2|0.5
chios|키오스|GEN|aegean|1|0.3
rhodes|로도스|OTT|aegean|2|0.2
istanbul|이스탄불|OTT|ottoman|3|0.6
famagusta|파마구스타|VEN|aegean|2|0.05
beirut|베이루트|OTT|maghreb|2|0.4
alexandria|알렉산드리아|OTT|maghreb|3|0.05
caffa|카파|OTT|ottoman|2|0.4
trabzon|트라브존|OTT|ottoman|2|0.7
sinop|시노프|OTT|ottoman|1|0.2
kilia|킬리야|OTT|ottoman|1|0
porto|포르투|POR|iberian|2|0.8|41.15,-8.6108
malaga|말라가|ESP|iberian|2|0.4|36.71944,-4.42
cartagena|카르타헤나|ESP|iberian|1|0.3|37.6019,-0.9842
saintmalo|생말로|FRA|french|1|0.1|48.6494,-2.0261
calais|칼레|ENG|english|1|0|50.94806,1.85639
plymouth|플리머스|ENG|english|1|0.3|50.37139,-4.14222
southampton|사우샘프턴|ENG|english|1|0.05|50.9025,-1.40417
newcastle|뉴캐슬|ENG|english|1|0.4|54.97389,-1.61333
cork|코크|ENG|english|1|0.3|51.89722,-8.47
aberdeen|애버딘|SCO|english|1|0.2|57.15,-2.11
trondheim|트론헤임|DEN|nordic|2|0.2|63.42972,10.39333
oslo|오슬로|DEN|nordic|1|0.4|59.91333,10.73889
torshavn|토르스하운|DEN|nordic|1|0.5|62.01167,-6.7675
vardo|바르되|DEN|nordic|1|0.1|70.37028,31.11056
konigsberg|쾨니히스베르크|POL|hanse|2|0|54.71,20.51
stettin|슈테틴|HAN|hanse|1|0.1|53.4325,14.54806
turku|투르쿠|SWE|nordic|1|0.1|60.4517,22.2669
livorno|리보르노|FLO|italian|1|0|43.55194,10.30833
bari|바리|ESP|italian|1|0|41.12528,16.86667
spalato|스팔라토|VEN|italian|1|0.3|43.51,16.44
athens|아테네|OTT|aegean|1|0.3|37.943,23.64694
antalya|안탈리아|OTT|ottoman|1|0.5|36.88694,30.70333
jaffa|야파|OTT|maghreb|1|0.3|32.05222,34.75306
benghazi|벵가지|OTT|maghreb|1|0|32.11667,20.06667
varna|바르나|OTT|ottoman|1|0.2|43.21667,27.91667
azov|아조프|OTT|ottoman|1|0|47.10833,39.41806
bejaia|부지|ESP|maghreb|1|0.7|36.75111,5.06417
ajaccio|아작시오|GEN|italian|1|0.4|41.9267,8.7369'''
def load(M):
    import json,os
    R={r['name']:r for r in json.load(open(os.path.join(M,'ports60.json'),encoding='utf-8'))}; out=[]
    for l in T.splitlines():
        c=l.split('|'); r=R.get(c[1])
        if len(c)>6: la,lo=map(float,c[6].split(','))
        else: la,lo=r['lat'],r['lon']
        out.append(dict(id=c[0],ko=c[1].split('(')[0],nation=c[2],kit=c[3],size=int(c[4]),hill=float(c[5]),lat=la,lon=lo,tier=(r or {}).get('tier',3),goodsText=(r or {}).get('goods','')))
    return out
