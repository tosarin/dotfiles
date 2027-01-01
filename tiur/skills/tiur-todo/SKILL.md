---
name: tiur-todo
description: Tiurでやることの作成、今週の横断取得、進捗・完了・再開、分割と通知希望を扱う。
---

# tiur-todo

~/Tiur/AGENTS.md と対象の入口を確認し、作成時は ~/Tiur/templates/ の該当雛形を使う。
[状態と日時](references/dates.md)を確認。所属未定はme。todos/に1件1ファイル、同名は日付や説明で区別し上書きしない。横断時はmeと実効activeの各プロジェクトで未完了を抽出し、待機・期限超過・予定日・着手制限・日付なしを区別。親の終了確認時は非activeも含む全子孫を対象にする。
書込み前は[条件と権限](references/close.md)を確認。空欄・未達・根拠なしなら完了を保留。明示的に閉じて日時と状態を再読する。再開は終了履歴を残す。通知操作は[通知](references/notify.md)に従い登録結果を別に報告。
