#  Qiita Backlog Notifier

Qiita のストックを分析して、**「後回しにしている技術」** を抽出し  
毎朝 9:00 JST に Slack に通知する GitHub Actions プロジェクトです。

---

##  機能
- Qiita API v2 を利用して自分のストック記事・投稿記事を取得
- タグごとに集計して「ストック数」と「自分の投稿数」を比較
- **後回しスコア = ストック数 − 2 × 投稿数**
- 上位タグをランキング化して Slack に自動通知
- GitHub Actions の `schedule` (cron) で毎日定期実行

---

##  ディレクトリ構成

```plaintext
qiita-backlog-notifier/
├─ .github/
│   └─ workflows/
│       └─ qiita_backlog.yml      # GitHub Actions ワークフロー定義
├─ notify_qiita_backlog.py        # Python スクリプト（Slack Block Kit 通知）
├─ requirements.txt               # Python 依存パッケージ
└─ README.md                      
