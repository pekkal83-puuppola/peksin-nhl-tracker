import datetime, logging
from flask import Flask, jsonify, request, send_from_directory
import nhl
app = Flask(__name__, static_folder='static', static_url_path='')
@app.get('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')
@app.get('/health')
def health():
    return {'status':'ok'}
@app.get('/api/<kind>')
def api(kind):
    if kind not in ('daily','games','season','league'):
        return jsonify(error='Tuntematon tilasto'),404
    try:
        day=datetime.date.fromisoformat(request.args.get('date',str(nhl.today())))
    except ValueError:
        return jsonify(error='Virheellinen päivämäärä'),400
    try:
        data={'daily':lambda:nhl.fetch(day),'games':lambda:[[],nhl.games_for(day)],'season':lambda:nhl.standings(day),'league':nhl.league}[kind]()
        return jsonify(data)
    except Exception:
        app.logger.exception('NHL request failed')
        return jsonify(error='NHL-tietojen haku epäonnistui. Yritä uudelleen.'),502
@app.after_request
def headers(response):
    if request.path.startswith('/api/') or request.path in ('/','/index.html','/sw.js','/manifest.json'):
        response.headers['Cache-Control']='no-store'
    response.headers['X-Content-Type-Options']='nosniff'
    return response
