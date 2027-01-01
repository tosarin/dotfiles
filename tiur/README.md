# Tiur の環境復旧

ここにはMac上のTiurを動かすための設定とスクリプトを保管する。Vaultの資料はGoogle Driveの `Tiur/Backup/Current`、変更・削除前の版は `History` から復旧する。開発資産は各リポジトリで管理する。

## Codex の設定を戻す

既存の設定を退避し、差分を確認してから統合する。旧来の `dotfilesLink.sh` は使わない。

| このディレクトリ内のコピー | Macの使用先 |
|---|---|
| `skills/tiur-*`（5件） | `~/.agents/skills/` |
| `codex/skills/google-drive-gwscli/` | `~/.codex/skills/google-drive-gwscli/` |
| `codex/AGENTS.md` | `~/.codex/AGENTS.md` のTiur共通指示 |
| `codex/settings.toml` | `~/.codex/config.toml` の該当2項目 |

Codexの新しいセッションで各Skillを確認する。依頼時のDrive転送は別途gwscliを導入して認証する。バックアップ用のrcloneとは認証を分ける。

## バックアップを復旧する

1. 先にDriveのCurrentから別の空フォルダに資料を復元し、内容を確認してから `~/Tiur/` に置く。空のVaultから転送を開始しない。Vault内の `projects/tiur-system/guides/recovery.md` に停止・選択復旧の手順がある。
2. Python 3.11以降とHomebrew版rcloneを用意し、`transfer.py` のrcloneのパスを確認する。このディレクトリで次を実行する。生成したplistは既存の異なる設定を上書きしない。

   ```sh
   python3 -B test_backup.py
   python3 render_plist.py
   plutil -lint local.tiur.backup.plist
   ```

3. 同一Googleアカウントと既存の個人用OAuthクライアントでrcloneの `tiur:` を再認証する。権限は `drive.file`。既存の保存先が見えない場合は中断する。Drive画面と照合した `Tiur/Backup` のフォルダIDを `~/.local/state/tiur/backup-folder-id` に保存する。認証情報と状態ファイルはGit管理外。
4. 隔離先で旧版復元を試し、`filters.txt` の除外ルールを確認する。全階層の `.workspace/` と `.agents-workspace/` は配下ごと除外し、通常の `.media/` は含める。`python3 transfer.py dry-run` で安全検査を行う。差分の詳細を見るには `rclone check ~/Tiur tiur:Tiur/Backup/Current --filter-from filters.txt --ignore-case --drive-skip-shortcuts` を使用する。
5. 転送対象と削除候補の確認後にだけ `~/.local/state/tiur/enabled-backup` を作成し、生成したplistを `~/Library/LaunchAgents/` にコピーして登録する。登録時に転送が始まる。

   ```sh
   launchctl bootstrap "gui/$(id -u)" "$HOME/Library/LaunchAgents/local.tiur.backup.plist"
   ```

## 稼働確認と更新

ログイン時・3,600秒間隔・日曜03:00（Mac現地）に起動する。通常はサイズ・更新日時で差分を判定する。週次はCurrentのMD5を全件照合する。検査失敗時は24時間経過後または次の週次枠で再試行する。`python3 transfer.py verify` は転送せず検査のみ行う。`~/.local/state/tiur/` でbackupとverifyそれぞれの `.success` と `.failure` の時刻を確認する。

SkillsとCodex設定は手動で更新する。バックアップ処理はこの作業ツリーのコードを直接実行するため、変更時はテストを行う。時刻を変える場合はテンプレート、`due()`、テストを揃え、生成したplistを再登録する。公開前に差分を確認し、個人資料や認証情報を含めない。
