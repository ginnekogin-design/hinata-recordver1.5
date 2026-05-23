# ひなた記録 Ver.1.5 文字起こし対応版

## 機能

- 職員名プルダウン
- 利用者名プルダウン
- 開始/終了ボタン
- ブラウザ録音
- 録音ファイル保存
- OpenAI APIによる文字起こし
- 文字起こし結果の修正
- 補足メモ
- 記録案作成
- CSV保存/ダウンロード

## GitHubへ入れるファイル

- app.py
- requirements.txt
- README.md

## Streamlit Secrets設定

Streamlit Cloudのアプリ画面で、Settings → Secrets に以下を入れてください。

OPENAI_API_KEY = "ここにOpenAI APIキー"

## 注意

- Ver.1.5はOpenAI APIキーが必要です。
- API利用には料金が発生する場合があります。
- 個人情報を扱うため、本番利用時は公開範囲・保存先・アクセス制限に注意してください。
- Streamlit Community Cloudのローカルファイル保存は本番向きではありません。
