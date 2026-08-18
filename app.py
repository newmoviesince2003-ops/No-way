from flask import Flask, request, jsonify
from flask_cors import CORS
import yt_dlp
import os

app = Flask(__name__)
CORS(app)

port = int(os.environ.get('PORT', 5000))

@app.route('/')
def home():
    return 'YouTube Downloader API is live!'

@app.route('/api/download')
def download():
    url = request.args.get('url')
    if not url:
        return jsonify({'success': False, 'message': 'URL required'}), 400

    try:
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

        formats = []
        for f in info.get('formats', []):
            # sirf video+audio wale jo directly playable hain
            if f.get('vcodec') != 'none' and f.get('acodec') != 'none':
                formats.append({
                    'quality': f.get('format_note') or f.get('height', ''),
                    'itag': f.get('format_id'),
                    'mimeType': f.get('ext', 'mp4'),
                    'url': f.get('url'),
                    'filesize': f.get('filesize'),
                })

        # quality ke hisaab se sort karo
        formats.sort(key=lambda x: int(str(x['quality']).replace('p','').split('.')[0]) if str(x['quality']).replace('p','').isdigit() else 0, reverse=True)

        return jsonify({
            'success': True,
            'title': info.get('title'),
            'thumbnail': info.get('thumbnail'),
            'duration': info.get('duration'),
            'formats': formats
        })

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=port)
