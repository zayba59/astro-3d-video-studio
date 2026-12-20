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
sources=['https://nssdc.gsfc.nasa.gov/planetary/factsheet/']
def episode(k):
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
