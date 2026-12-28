# music-production-skills

音楽制作の File と Folder を整理する Agent Skills です。

| Skill | 役割 |
|---|---|
| [session-folders](.agents/skills/session-folders/SKILL.md) | Dolby Atmos（ADM）と Stereo の制作 Folder を作成または整理し、WaveLab での Stereo Mastering の手順を案内する |
| [file-naming](.agents/skills/file-naming/SKILL.md) | Project、Demo、Pre-Master、Master の名前を規則に合わせる |
| [stem-sorting](.agents/skills/stem-sorting/SKILL.md) | Stem や Multitrack の名前を統一し、種類別の Folder に分ける |

## 使い方

お使いのエージェントに次のように依頼してください。

```text
https://github.com/soumaotsubo/music-production-skills の AGENTS.md を読んで、インストールと使い方を案内して
```

インストールのコマンド、設定、依頼の例は [AGENTS.md](AGENTS.md) にあります。使う前に下の「機密情報」と「免責」を確認してください。

## 仕組み

File を移動する前に、移動前と移動後の対応表を提示して了承を得ます。移動に失敗したときは自動で元の状態に戻り、完了後も元に戻せます。Audio File の内容は変更しません。

- [制作 Folder の共通の決まり](.agents/skills/session-folders/references/hierarchy.md)
- [Dolby Atmos（ADM）の階層と手順](.agents/skills/session-folders/references/adm.md)
- [Stereo の階層と手順](.agents/skills/session-folders/references/stereo.md)
- [命名規則](.agents/skills/file-naming/references/naming-rules.md)

### 制約

- macOS でだけ動作します。
- 移動後に参照先を書き換える処理に対応しているのは、Dolby Atmos Album Assembler の `.da3` だけです。ほかの Project は、アプリで参照をリンクし直す必要があります。
- Project File は各社の公開仕様に基づいて解析していないため、アプリの更新で読み取れなくなることがあります。
- ADM の fps は判定できません。
- `session-folders` は別のディスクへの移動に対応していません。
- `stem-sorting` は名前から種類を判断します。最終的には実際に聴いて確認してください。

### 機密情報

未発表作品の Project には機密情報が含まれることがあります。Skill を使っている間、エージェントは次の情報を読み取ります。その内容はエージェントの提供元のサーバーに送信されます。

- Artist 名や未発表の曲名、案件名を含む Folder 名と File 名
- ユーザー名やボリューム名を含む Project File 内の Audio File のパス
- 指示 File に記載した設定

Skill のスクリプトは Audio の内容を外部へ送信しません。

機密情報を扱う案件には、法人向けプランの使用をおすすめします。Claude の Team や Enterprise は、入力内容がデフォルトでモデルの学習に使われず、組織でデータの取り扱いを管理できるプランです。ほかのエージェントでも同等のプランを選んでください。個人向けのプランでは、設定によって会話の内容が学習に使われることがあります。

使用前に次の 2 点を確認してください。

- 契約しているプランの規約とデータの取り扱いの設定
- 案件の秘密保持契約が外部サービスへの送信を認めているか

### 免責

この Skill は現状のまま、保証を付けずに提供します。使うかどうかの判断と、使った結果については利用者の責任です。作者は、この Skill を使ったこと、または使えなかったことによって生じた損害について責任を負いません。責任を負わない損害には、次のものが含まれます。

- 制作データの消失、破損、上書き、意図しない移動や改名
- Project の参照切れと、開けなくなった Project の復旧作業
- 納期の遅延、納品物の取り違え、誤ったバージョンの配信
- エージェントやその提供元を経由した機密情報の漏えい
- 取引先や第三者との間で生じた損害、紛争、契約違反
- エージェントの誤った判断や指示と異なる動作
- アプリや OS の更新によって Skill が動作しなくなること

自動で元に戻す仕組みや `undo` では、すべての失敗から復旧できるとは限りません。Backup を取り、結果を自分で確認してから次の工程へ進んでください。

不具合の修正、問い合わせへの回答、継続的な更新は約束するものではありません。保証と責任の範囲は [MIT License](LICENSE) の定めに従います。

各製品の名称は各権利者の商標です。このリポジトリは各社とは関係がありません。

### ライセンス

[MIT License](LICENSE)
