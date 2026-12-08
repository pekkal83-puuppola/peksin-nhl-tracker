# Peksin NHL Tracker – HTTPS Ready

1. Pura ZIP. Luo GitHubissa uusi private repository `peksin-nhl-tracker`.
2. Lataa kaikki puretut tiedostot ja static-kansio GitHubiin. Varmista, että app.py ja render.yaml ovat repositorion juuritasolla.
3. Kirjaudu Renderiin (https://dashboard.render.com/) GitHub-tunnuksella. Valitse New > Blueprint ja yhdistä repository. Tarkista Free-plan ja hyväksy julkaisu.
4. Vaihtoehtoisesti New > Web Service: Python, Free, build `pip install -r requirements.txt`, start `gunicorn --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 180 app:app`.
5. Avaa Renderin antama HTTPS-osoite. Android: Chrome > valikko > Asenna sovellus / Lisää aloitusnäyttöön. iPhone: Safari > Jaa > Lisää Koti-valikkoon.

Ilmainen palvelu voi nukahtaa käyttämättömänä. Ensimmäinen avaus voi kestää. NHL:n rajapinta voi muuttua tai rajoittaa pyyntöjä. Sovellus on julkisesti käytettävissä osoitteen tietäville, vaikka GitHub-repository olisi yksityinen.

Paikallinen testi: `pip install -r requirements.txt` ja `python -m flask --app app run`. Avaa http://127.0.0.1:5000. Päivämäärä tarkoittaa ottelun alkamispäivää Suomen ajassa. Sarjataulukko on aina nykyhetkeltä. Pistepörssi on valitun päivän kauden runkosarjan kokonaistilasto, ei historiallinen tilannekuva.
