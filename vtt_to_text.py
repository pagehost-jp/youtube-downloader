#!/usr/bin/env python3
"""
VTTファイルをテキストファイルに変換するスクリプト
重複を削除して、読みやすいテキストのみを抽出します
"""
import re
import sys

def vtt_to_text(vtt_file_path):
    """VTTファイルからテキストのみを抽出"""
    with open(vtt_file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # タイムスタンプの行を削除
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

        # タイムタグを削除 (<00:00:00.240> など)
        cleaned_line = re.sub(r'<[^>]+>', '', line)
        cleaned_line = re.sub(r'<c>', '', cleaned_line)
        cleaned_line = re.sub(r'</c>', '', cleaned_line)

        # align:start position:0% などの属性を削除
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

    return '\n'.join(unique_lines)

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("使い方: python3 vtt_to_text.py <VTTファイルパス>")
        sys.exit(1)

    vtt_file = sys.argv[1]
    text = vtt_to_text(vtt_file)

    # 出力ファイル名を生成
    output_file = vtt_file.replace('.vtt', '_テキスト.txt')

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(text)

    print(f"✓ 変換完了！")
    print(f"  入力: {vtt_file}")
    print(f"  出力: {output_file}")
