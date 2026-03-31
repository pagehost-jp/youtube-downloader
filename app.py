from flask import Flask, render_template, request, jsonify, session
import random
import yt_dlp
import os
import json
import glob
import subprocess
import time
import re

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # セッション用

# 設定ファイルのパス
CONFIG_FILE = 'config.json'

# デフォルトのダウンロード先
DEFAULT_DOWNLOAD_FOLDER = '/Users/admin/Downloads/'

# 設定を読み込む
def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    return {'download_folder': DEFAULT_DOWNLOAD_FOLDER}

# 設定を保存する
def save_config(config):
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=2)

# 設定を読み込み
config = load_config()
DOWNLOAD_FOLDER = config.get('download_folder', DEFAULT_DOWNLOAD_FOLDER)
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

def vtt_to_text(vtt_file_path, delete_vtt=True):
    """VTTファイルからテキストのみを抽出して、テキストファイルを作成"""
    try:
        with open(vtt_file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        lines = content.split('\n')
        text_lines = []

        for line in lines:
            # ヘッダー行をスキップ
            if line.startswith('WEBVTT') or line.startswith('Kind:') or line.startswith('Language:'):
                continue
            # タイムスタンプの行をスキップ
            if '-->' in line:
                continue
            # 空行をスキップ
            if not line.strip():
                continue

            # タイムタグを削除
            cleaned_line = re.sub(r'<[^>]+>', '', line)
            cleaned_line = re.sub(r'align:\w+\s+position:\d+%', '', cleaned_line)
            cleaned_line = cleaned_line.strip()

            if cleaned_line:
                text_lines.append(cleaned_line)

        # 重複を削除しつつ順序を保持
        seen = set()
        unique_lines = []
        for line in text_lines:
            if line not in seen:
                seen.add(line)
                unique_lines.append(line)

        # テキストファイルを作成
        text_file_path = vtt_file_path.replace('.ja.vtt', '.txt').replace('.vtt', '.txt')
        with open(text_file_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(unique_lines))

        # VTTファイルを削除
        if delete_vtt and os.path.exists(vtt_file_path):
            os.remove(vtt_file_path)

        return text_file_path
    except Exception as e:
        print(f"VTT to text conversion error: {e}")
        return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/get_config', methods=['GET'])
def get_config():
    """現在の設定を取得"""
    return jsonify(load_config())

@app.route('/update_config', methods=['POST'])
def update_config():
    """設定を更新"""
    global DOWNLOAD_FOLDER
    data = request.json
    new_folder = data.get('download_folder')

    if not new_folder:
        return jsonify({'error': 'ダウンロードフォルダが指定されていません'}), 400

    # フォルダが存在しない場合は作成
    try:
        os.makedirs(new_folder, exist_ok=True)
        config = {'download_folder': new_folder}
        save_config(config)
        DOWNLOAD_FOLDER = new_folder
        return jsonify({'success': True, 'download_folder': new_folder})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/get_info', methods=['POST'])
def get_info():
    """YouTubeの動画情報を取得"""
    data = request.json
    url = data.get('url')

    if not url:
        return jsonify({'error': 'URLが指定されていません'}), 400

    try:
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

            return jsonify({
                'title': info.get('title', '不明'),
                'thumbnail': info.get('thumbnail', ''),
                'duration': info.get('duration', 0),
                'formats': [
                    {
                        'format_id': f.get('format_id'),
                        'format_note': f.get('format_note', ''),
                        'ext': f.get('ext', ''),
                        'filesize': f.get('filesize', 0)
                    }
                    for f in info.get('formats', [])
                    if f.get('vcodec') != 'none'  # 動画を含むフォーマットのみ
                ][:5]  # 上位5つまで
            })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/select_folder', methods=['POST'])
def select_folder():
    """フォルダ選択ダイアログを開く"""
    try:
        # macOSのネイティブフォルダ選択ダイアログを開く
        script = '''
        tell application "System Events"
            activate
            set selectedFolder to choose folder with prompt "ダウンロード先フォルダを選択してください"
            return POSIX path of selectedFolder
        end tell
        '''
        result = subprocess.run(
            ['osascript', '-e', script],
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            folder_path = result.stdout.strip()
            return jsonify({'success': True, 'path': folder_path})
        else:
            return jsonify({'error': 'フォルダ選択がキャンセルされました'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/open_folder', methods=['POST'])
def open_folder():
    """Finderでダウンロードフォルダを開く"""
    try:
        subprocess.run(['open', DOWNLOAD_FOLDER])
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/download', methods=['POST'])
def download():
    """YouTube動画をダウンロード（ffmpeg不要版）"""
    data = request.json
    url = data.get('url')
    format_type = data.get('format', 'mp4')  # mp4, mp3, or subtitle
    quality = data.get('quality', 'best')

    if not url:
        return jsonify({'error': 'URLが指定されていません'}), 400

    try:
        if format_type == 'subtitle':
            # 字幕のみをダウンロード
            ydl_opts = {
                'skip_download': True,  # 動画はダウンロードしない
                'writesubtitles': True,  # 字幕をダウンロード
                'writeautomaticsub': True,  # 自動生成字幕もダウンロード
                'subtitleslangs': ['ja', 'ja-JP'],  # 日本語のみ（エラーを減らす）
                'subtitlesformat': 'vtt',  # VTT形式（テキスト形式）
                'outtmpl': os.path.join(DOWNLOAD_FOLDER, '%(title)s.%(ext)s'),
                'quiet': True,
                'ignoreerrors': True,  # エラーを無視
                'no_warnings': True,  # 警告を非表示
            }

            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url, download=True)
                    title = info.get('title', 'video')

                    # 字幕ファイルを探す（より柔軟に）
                    time.sleep(1)  # ファイルが書き込まれるまで少し待つ

                    # 全ての字幕ファイルを探す
                    subtitle_patterns = [
                        os.path.join(DOWNLOAD_FOLDER, '*.ja.vtt'),
                        os.path.join(DOWNLOAD_FOLDER, '*.ja-JP.vtt'),
                        os.path.join(DOWNLOAD_FOLDER, '*.vtt'),
                        os.path.join(DOWNLOAD_FOLDER, '*.srt'),
                    ]

                    subtitle_files = []
                    for pattern in subtitle_patterns:
                        found_files = glob.glob(pattern)
                        if found_files:
                            # 最新のファイルを取得
                            subtitle_files = sorted(found_files, key=os.path.getmtime, reverse=True)
                            break

                    if subtitle_files:
                        vtt_file = subtitle_files[0]

                        # VTTファイルをテキストファイルに変換（VTTは削除）
                        text_file = vtt_to_text(vtt_file, delete_vtt=True)

                        if text_file:
                            text_filename = os.path.basename(text_file)
                            return jsonify({
                                'success': True,
                                'filename': text_filename,
                                'path': f'{DOWNLOAD_FOLDER}/'
                            })
                        else:
                            filename = os.path.basename(vtt_file)
                            return jsonify({
                                'success': True,
                                'filename': filename,
                                'path': f'{DOWNLOAD_FOLDER}/'
                            })
                    else:
                        return jsonify({'error': 'この動画には日本語の字幕がありません。字幕がある動画で試してください。'}), 400

            except Exception as e:
                error_msg = str(e)
                if '429' in error_msg or 'Too Many Requests' in error_msg:
                    return jsonify({'error': 'アクセス制限がかかっています。少し待ってから再試行してください（1-2分後）'}), 429
                else:
                    return jsonify({'error': f'字幕のダウンロードに失敗しました: {error_msg}'}), 500

        elif format_type == 'mp3':
            # MP3の代わりにM4A（音声のみ）をダウンロード
            # ffmpegなしでも動作します
            ydl_opts = {
                'format': 'bestaudio[ext=m4a]/bestaudio/best',
                'outtmpl': os.path.join(DOWNLOAD_FOLDER, '%(title)s.%(ext)s'),
                'quiet': True,
            }
        else:  # mp4
            # ffmpegなしで動作する統合済みフォーマットを選択
            # まず統合済みMP4を探し、なければベストを選択
            ydl_opts = {
                'format': 'best[ext=mp4]/best',
                'outtmpl': os.path.join(DOWNLOAD_FOLDER, '%(title)s.%(ext)s'),
                'quiet': True,
            }

        if format_type != 'subtitle':
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)

                return jsonify({
                    'success': True,
                    'filename': os.path.basename(filename),
                    'path': f'{DOWNLOAD_FOLDER}/'
                })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# --- タイトルクッカー機能 ---

@app.route('/title_cooker')
def title_cooker():
    """タイトルクッカーの表示"""
    return render_template('title_cooker.html')

@app.route('/generate_titles', methods=['POST'])
def generate_titles():
    """バズるタイトルを生成（AIエンジン）"""
    data = request.json
    topic = data.get('topic', 'カレー')
    vibe = data.get('vibe', '王道')
    target = data.get('target', '一般')
    keywords = data.get('keywords', [])

    # タイトルの方程式（シミュレーション）
    # 本来はOpenAI等のAPIを呼び出しますが、ここでは高精度なテンプレートエンジンを使用
    
    categories = [
        {
            "name": "🔥 【王道・食欲直撃】型",
            "description": "サムネイルを見た瞬間に味が想像できて食べたくなるパターン",
            "titles": [
                f"【白米泥棒】タレまで飲み干したい...究極の{topic}",
                f"なぜ今までやらなかったのか。{topic}を最高に美味しく食べる方法",
                f"【中毒性注意】一口食べたら止まらない危険な{topic}",
                f"一口で飛ぶ。ガッツリいきたい日の絶品{topic}",
                f"ご飯が秒で消える...！パンチ効きまくりの「{topic}」がヤバい",
                f"「ウマい！」の歓声があがる。誰もが唸る基本の{topic}",
                f"もう他に行けない。胃袋を掴んで離さない最強の{topic}",
                f"【黄金比】この味付けで失敗ゼロ。最高に美味しい{topic}",
                f"あの店の味を完全再現！家族が奪い合う{topic}の作り方",
                f"【悪魔のウマさ】{topic}はコレが一番！カンタン最高のおかず"
            ]
        },
        {
            "name": "✨ 【ギャップ・意外性】型",
            "description": "「えっ？」と思わせて詳細を見たくさせるクリック誘導パターン",
            "titles": [
                f"炒める前に〇〇するだけ！？いつもの{topic}が劇的に変わる魔法",
                f"高級店ですか？と聞かれる。ある調味料で作る{topic}の秘密",
                f"誰も知らない。たった50円で{topic}を劇的に美味しくする方法",
                f"【衝撃】今まで食べていた{topic}は何だったのか...",
                f"9割の人が間違っている。本当に正しい{topic}の作り方",
                f"〇〇は捨てないで！嘘みたいにウマくなる{topic}の隠し味",
                f"マジで教えてたくなかった...スーパーの食材が化ける{topic}の裏技",
                f"【だまされたと思ってやってみて】1手間で{topic}がお店の味に！",
                f"【常識が覆る】もう二度と前の作り方には戻れない{topic}",
                f"「え、それ入れるの？」普通に作るより100倍ウマい{topic}"
            ]
        }
    ]

    return jsonify({"categories": categories})

if __name__ == '__main__':
    app.run(debug=True, port=8000)
