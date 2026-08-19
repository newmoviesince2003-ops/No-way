from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os
import re
import threading
import time

app = Flask(__name__)
CORS(app)

port = int(os.environ.get('PORT', 5000))

RAPIDAPI_KEY = '881861dd5bmsh789f2276906527bp1131d3jsn4e68e6f4f425'
RAPIDAPI_HOST = 'social-media-video-downloader.p.rapidapi.com'

def extract_id(url):
    m = re.search(r'(?:v=|youtu\.be\/|\/shorts\/)([A-Za-z0-9_-]{11})', url)
    return m.group(1) if m else url

# Keep alive — server jaagta rahega
def keep_alive():
    while True:
        time.sleep(840)
        try:
            requests.get(f'https://ytdownloaderhubfast-zslb.onrender.com/')
            print('Keep alive ping sent')
        except:
            pass

thread = threading.Thread(target=keep_alive)
thread.daemon = True
thread.start()

@app.route('/')
def home():
    return 'YouTube Downloader API is live!'

@app.route('/api/download')
def download():
    url = request.args.get('url')
    if not url:
        return jsonify({'success': False, 'message': 'URL required'}), 400

    try:
        response = requests.get(
            'https://social-media-video-downloader.p.rapidapi.com/youtube/v3/video/details',
            headers={
                'x-rapidapi-key': RAPIDAPI_KEY,
                'x-rapidapi-host': RAPIDAPI_HOST
            },
            params={
                'videoId': extract_id(url),
                'urlAccess': 'proxied',
                'renderableFormats': '144p,240p,360p,480p,720p,1080p,1440p,2160p',
                'getTranscript': 'false'
            }
        )
        data = response.json()
        contents = data.get('contents', [])

        formats = []
        title = ''
        thumbnail = ''
        duration = 0

        for item in contents:
            meta = item.get('metadata', {})
            if meta.get('title'):
                title = meta.get('title', '')
            if meta.get('thumbnail'):
                thumbnail = meta.get('thumbnail', '')
            if meta.get('approx_duration_ms'):
                duration = int(meta.get('approx_duration_ms', 0)) // 1000

            for v in item.get('videos', []):
                q = v.get('quality', '') or v.get('label', '')
                u = v.get('url', '')
                if u and q:
                    formats.append({
                        'quality': q,
                        'mimeType': 'mp4',
                        'url': u
                    })

        seen = set()
        unique_formats = []
        for f in formats:
            if f['quality'] not in seen:
                seen.add(f['quality'])
                unique_formats.append(f)

        order = ['2160p','1440p','1080p','720p','480p','360p','240p','144p']
        unique_formats.sort(key=lambda x: order.index(x['quality']) if x['quality'] in order else 99)

        return jsonify({
            'success': True,
            'title': title,
            'thumbnail': thumbnail,
            'duration': duration,
            'formats': unique_formats
        })

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=port)
