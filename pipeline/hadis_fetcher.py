import json, urllib.request, random
BOOKS=[("Sahih al-Bukhari","Imam Bukhari","ara-bukhari","eng-bukhari"),
       ("Sahih Muslim","Imam Muslim","ara-muslim","eng-muslim")]
FALLBACK=[{"arabic":"إِنَّمَا الْأَعْمَالُ بِالنِّيَّاتِ","english":"Actions are judged by intentions.","book":"Sahih Muslim","imam":"Imam Muslim","hadith_no":"55"}]
def fetch_hadis():
    try:
        book,imam,ar_ed,en_ed=random.choice(BOOKS)
        req=urllib.request.Request("https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/"+ar_ed+".json", headers={"User-Agent":"bot"})
        ar=json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8")).get("hadiths",[])
        req2=urllib.request.Request("https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/"+en_ed+".json", headers={"User-Agent":"bot"})
        en=json.loads(urllib.request.urlopen(req2, timeout=30).read().decode("utf-8")).get("hadiths",[])
        if ar and en:
            i=random.randrange(min(len(ar),len(en)))
            return {"arabic":ar[i].get("text",""),"english":en[i].get("text",""),"book":book,"imam":imam,"hadith_no":str(ar[i].get("hadithnumber","1"))}
    except Exception as e: print("[Hadis]",e)
    return random.choice(FALLBACK)
