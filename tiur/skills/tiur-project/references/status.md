## 023　Projectのライフサイクル

### 023-1・2　自身の状態と実効状態

各 `index.md` の `status` に `active`（活動中）、`paused`（休止中）、`archived`（終了・保管）のいずれかを記録する。自身と祖先全体を見て、`archived > paused > active` の優先順で実効状態を算出する。実効状態は保存しない。

| 親の実効状態＼子自身 | active | paused | archived |
|---|---|---|---|
| active | active | paused | archived |
| paused | paused | paused | archived |
| archived | archived | archived | archived |

親の変更時に子のYAMLを書き換えない。親を再開すれば、休止していた子は休止状態に戻る。日常の計画では実効状態がactiveのProjectを基本とし、過去の知識の検索では終了済みの記録も参照できる。

### 023-3〜6　変更手順と権限

1. AIは作成・休止・再開・アーカイブを提案できる。本人が決定する。すでに明示された決定を再確認しない。
2. **休止・アーカイブの前に子孫を含む未完了Todoをすべて確認する。** `waiting` も対象。AIが整理案を出し、完了・中止・別Projectへの移動で解消する。未完了が残れば状態変更を保留する。親を閉じるために未達成のTodoを完了扱いにしない。
3. 当該Projectの `status` を変更し、`## Timeline` に日付、変更内容、分かる範囲の理由を古い順に追記する。親の変更だけで実効状態が変わった子には追記しない。
4. Timelineには重要な節目や方針転換も残す。細かな日次作業は省き、経緯が長ければ資料へリンクする。
5. `me/index.md` のみ `active` 固定。配下の子Projectは通常どおり扱う。常時activeであっても、本人情報を無条件に読み込まない。
