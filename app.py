from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os
import re

app = Flask(__name__)
CORS(app)

port = int(os.environ.get('PORT', 5000))

RAPIDAPI_KEY = '881861dd5bmsh789f2276906527bp1131d3jsn4e68e6f4f425'
RAPIDAPI_HOST = 'social-media-video-downloader.p.rapidapi.com'

def extract_id(url):
    m = re.search(r'(?:v=|youtu\.be\/|\/shorts\/)([A-Za-z0-9_-]{11})', url)
    return m.group(1) if m else url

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

        # contents array se data nikalo
        contents = data.get('contents', [])
        
        formats = []
        title = ''
        thumbnail = ''
        duration = 0

        for item in contents:
            # metadata se title/thumbnail
            meta = item.get('metadata', {})
            if meta.get('title'):
                title = meta.get('title', '')
            if meta.get('thumbnail'):
                thumbnail = meta.get('thumbnail', '')
            if meta.get('approx_duration_ms'):
                duration = int(meta.get('approx_duration_ms', 0)) // 1000

            # video formats
            for v in item.get('videos', []):
                q = v.get('quality', '') or v.get('label', '')
                u = v.get('url', '')
                if u:
                    formats.append({
                        'quality': q,
                        'mimeType': v.get('mime_type', 'mp4'),
                        'url': u
                    })

            # audio formats
            for a in item.get('audios', []):
                u = a.get('url', '')
                if u:
                    formats.append({
                        'quality': a.get('label', 'Audio'),
                        'mimeType': a.get('mime_type', 'mp3'),
                        'url': u
                    })

        return jsonify({
            'success': True,
            'title': title,
            'thumbnail': thumbnail,
            'duration': duration,
            'formats': formats
        })

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=port)
