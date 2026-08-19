from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os

app = Flask(__name__)
CORS(app)

port = int(os.environ.get('PORT', 5000))

RAPIDAPI_KEY = '881861dd5bmsh789f2276906527bp1131d3jsn4e68e6f4f425'
RAPIDAPI_HOST = 'social-media-video-downloader.p.rapidapi.com'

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

        formats = []
        # Debug — poora response return karo
        return jsonify({
            'success': True,
            'debug': data
        })
            formats.append({
                'quality': f.get('quality') or f.get('qualityLabel', ''),
                'mimeType': f.get('mimeType', 'mp4'),
                'url': f.get('url', '')
            })

        return jsonify({
            'success': True,
            'title': data.get('title', ''),
            'thumbnail': data.get('thumbnail', {}).get('url', ''),
            'duration': data.get('duration', 0),
            'formats': formats
        })

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

def extract_id(url):
    import re
    m = re.search(r'(?:v=|youtu\.be\/|\/shorts\/)([A-Za-z0-9_-]{11})', url)
    return m.group(1) if m else url

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=port)
