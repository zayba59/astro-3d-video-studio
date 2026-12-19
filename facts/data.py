mountains=[
('Mor Dağı',3807,'Toroslar','Mor Dağı, üç bin sekiz yüz yedi metreyle listeyi açıyor.'),
('Sönmez',3860,'Doğu Karadeniz','Sönmez zirvesi, Mor Dağı’ndan elli üç metre yüksek.'),
('Krenek',3871,'Doğu Karadeniz','Krenek, üç bin sekiz yüz yetmiş bir metre. Ama yalnız değil.'),
('Ketintepe',3871,'Aladağlar','Ketintepe de aynı yükseklikte. İkisi de yedinci sırada.'),
('Küçük Ağrı',3896,'Doğu Anadolu','Adı Küçük Ağrı, ama dört bin metreye sadece yüz dört metre uzak.'),
('Erciyes',3917,'Kayseri','İç Anadolu’nun en yüksek dağı Erciyes, beşinci sırada.'),
('Kaçkar',3937,'Doğu Karadeniz','Kaçkar, Erciyes’i yalnızca yirmi metreyle geçiyor.'),
('Süphan',4058,'Van Gölü’nün kuzeyi','Süphan ile dört bin metre sınırını aşıyoruz.'),
('Cilo',4135,'Uludoruk','Cilo’nun en yüksek noktası Uludoruk. Peki birinciyle farkı ne?'),
('Ağrı Dağı',5137,'Doğu Anadolu','Ağrı Dağı beş bin yüz otuz yedi metre. Fark tam bin iki metre!')]
# approximate equatorial diameters in km, mean orbital distances in millions of km, periods in Earth days
planets=[
('Merkür','b9a595',4879,57.9,88,'Güneş’e en yakın gezegen aynı zamanda en küçüğü.'),
('Venüs','e6a352',12104,108.2,225,'Venüs’ün çapı Dünya’nınkinden sadece altı yüz elli iki kilometre kısa.'),
('Dünya','3ea5f5',12756,149.6,365,'Evimiz Dünya, kayalık gezegenler arasında en büyük çapa sahip.'),
('Mars','d75532',6792,227.9,687,'Kızıl gezegen Mars’ın çapı, Dünya’nın yarısından biraz fazla.'),
('Jüpiter','e2ac82',142984,778.6,4333,'Jüpiter’in çapına on bir Dünya yan yana sığar.'),
('Satürn','f3d59c',120536,1433.5,10759,'Satürn ikinci sırada. Üstelik bu ölçüye halkalar dahil değil.'),
('Uranüs','7ad7dd',51118,2872.5,30687,'Uranüs daha hafif olsa da çapı Neptün’den büyük.'),
('Neptün','506bfa',49528,4495.1,60190,'Neptün, Dünya’nın neredeyse dört katı genişliğinde.')]
sources=['https://tr.wikipedia.org/wiki/Türkiye%27deki_dağlar_listesi','https://nssdc.gsfc.nasa.gov/planetary/factsheet/']
def episode(k):
    if k==0:
        return 'Türkiye’nin en yüksek 10 dağı','m','Zirvede fark kaç metre? Yan zirveler de bu listede.',[(a,b,c,d,'61dbca') for a,b,c,d in mountains]
    col=2+(k-1)%3
    title,unit,hook=[
      ('Gezegenlerin çapları','km','Yan yana kaç Dünya bir Jüpiter eder? Ekvator çaplarına bakalım.'),
      ('Güneş’e uzaklık','milyon km','Güneş’e ortalama uzaklıkta Dünya kaçıncı sırada?'),
      ('Bir yıl kaç gün?','Dünya günü','Neptün’de bir doğum günü için kaç Dünya günü beklerdin?')][col-2]
    rows=[]
    for a,color,b,c,d,line in sorted(planets,key=lambda p:p[col]):
        val=[b,c,d][col-2]
        phrase=[line,f'{a} ile Güneş arasında ortalama {str(c).replace(".",",")} milyon kilometre var.',f'{a} bir turunu yaklaşık {d} Dünya gününde tamamlıyor.'][col-2]
        rows.append((a,val,['Ekvator çapı','Ortalama uzaklık','Yörünge süresi'][col-2],phrase,color))
    return title,unit,hook,rows
