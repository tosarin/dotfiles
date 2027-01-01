---
name: tiur-project
description: Tiurのプロジェクト作成、親子・依存、移動、休止・再開・終了と入口の整合確認に使う。
---

# tiur-project

~/Tiur/AGENTS.md と対象の入口を確認し、作成時は ~/Tiur/templates/ の該当雛形を使う。
本人の決定を確認。作成・移動時は[構造](references/tree.md)を読み、目的を基準に配置。index.mdとAGENTS.mdだけで開始し、project.md のtitleを正式名に、project-instructions.md のtitle・purpose・rootを名前・目的・相対パスに置換。parentは親の名前とindexへの相対リンク、方針を継承する指示に置換し、親なしなら行を省く。両入口とリンクを再読する。恒常依存だけ理由と相対リンクを記す。
状態判定は[ライフサイクル](references/status.md)。meはactive固定。休止・終了前はtiur-todoで子孫のwaitingまで照合。未解消なら保留。対象だけ変更しTimelineに日付と理由を追記する。

プロジェクト新設時に `.media/` を先作りしない。移動・改名時は[構造](references/tree.md)に従い隠れた原本も確認する。

決定043により、全階層の `.workspace/` と `.agents-workspace/` はDrive保全対象外。開発資産はGitHubへのpush済み分が復旧範囲。AI作業記憶が消えても再開できるよう、確定事項や理由は権限の範囲で入口のTimelineや正式な記録に残す。この規定自体はpushの許可を与えない。
