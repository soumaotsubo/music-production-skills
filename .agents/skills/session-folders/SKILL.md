---
name: session-folders
description: Dolby Atmos（ADM）や Stereo の EP・Album の制作 Folder について、着手前の Template Folder を作る、または既存 Folder の階層を整理する。WaveLab で全曲をまとめる Stereo Mastering の手順も案内する。Atmos と Stereo、曲ごとの工程と全曲をまとめる工程、Pre-Master と完成品を分けて置き場所を決め、Project の参照切れに備えて移動する。「EP のフォルダーを作って」「アルバムのテンプレートを作って」「ADM のフォルダーを整理して」「マスタリングのフォルダーを整理して」「Atmos とステレオが混ざっているのを直して」「セッションの階層を見やすくして」「ADM の Folder を整理して」「Album の Template を作って」「ステレオマスターの手順を教えて」「ステレオのアルバムのフォルダーを作って」「DDP と 48-24 を書き出したい」「Gapless のマスターを作りたい」と頼まれたときに使う。
---

# 制作 Folder の作成と整理

EP・Album の制作 Folder を対象にする。Dolby Atmos（ADM）だけ、Stereo だけ、両方を一緒に扱う作品のどれにも使える。

新しく作るときも整理するときも、先に共通の資料と、扱う形式の資料を読む。

| 資料 | 内容 | 読むとき |
|---|---|---|
| [references/hierarchy.md](references/hierarchy.md) | 置き場所の判断、名前、`Pre-Master` と `_Archive`、起こりうる事象、両方を一緒に扱う形 | 必ず |
| [references/adm.md](references/adm.md) | Atmos の階層、Audio の流れ、アプリの選び方 | Atmos を扱う |
| [references/stereo.md](references/stereo.md) | Stereo の階層、Audio の流れ、WaveLab での Mastering の手順 | Stereo を扱う |

Track や Stem の改名は対象外とし、`stem-sorting` が使えればそれに任せる。macOS でだけ使える。

## ユーザーの設定

`AGENTS.md` や `CLAUDE.md` など、ユーザーの指示 File に次の設定があれば従う。なければ右の既定を使う。

| 設定 | 既定 |
|---|---|
| 制作 Folder を作る場所 | 聞く |
| Folder と File の名前の付け方 | `file-naming` が使えればその規則。なければ [references/hierarchy.md](references/hierarchy.md) の「名前の付け方」 |
| 全曲をまとめる工程で優先する Atmos のアプリ | 条件を示して選んでもらう |

## 新しく作る

1. Artist 名、作品名、曲順と曲名、扱う形式（Stereo、Atmos）、担当する工程を依頼文から読み取る。分からないものがあれば、まとめて一度だけ聞く。BPM は聞かず、依頼文になければ名前から省く。
2. 扱う形式の資料の「階層」に当てはめ、作る Folder を Tree で示す。両方を扱うなら、`hierarchy.md` の「Atmos と Stereo を一緒に扱う形」を使う。同名の Folder があれば作らずに知らせる。
3. 同じ資料のコマンドを案件に合わせて直し、`mkdir` で作る。担当する工程で使う Folder だけを作り、空のまま残りそうな Folder は作らない。`_Archive` だけは、空でも必ず作る。
4. Atmos を扱うなら、全曲で揃える Frame Rate（fps）と Bed 構成をユーザーに決めてもらう。揃っていないと、全曲をまとめる工程で WaveLab を使えない。受け取った ADM があれば、下の `S beds` で Bed 構成を調べて伝える。
5. Project File の保存先を工程ごとに伝える。次の工程に渡す File は `Pre-Master` に置き、読み込むときは Project へコピーせずにそこを参照するよう伝える。曲 Folder の中の `audio` や `History` は DAW が作るので、用意しない。

## スクリプト

`scripts/session_folder.py` は標準ライブラリだけで動く。この文書の `S` は `python3 "<この Skill の Folder>/scripts/session_folder.py"` を表す。実行するときは、この Skill の絶対パスに置き換える。

## 全曲をまとめる工程で使う Atmos のアプリを決める

WaveLab の Atmos モードは、全曲の fps と Bed 構成が同じときに使える。Dolby Atmos Album Assembler（`.da3`）は、揃っていない曲もまとめられる。この条件はアプリの更新で変わることがあるので、使うバージョンで確かめてもらう。

1. `S beds <ADM の Pre-Master がある Folder>` で Bed 構成を比べる。`00 Received` を直接参照する曲があれば、その Folder も調べて合わせて比べる。fps はスクリプトで判定できないので、アプリで確認してもらう。
2. fps と Bed 構成が全曲で同じなら、どちらも使える。優先するアプリの設定があればそれを、なければ両方を示して選んでもらう。
3. 揃っていなければ、どの曲の何が違うかを示す。WaveLab を使いたいなら、曲ごとの工程で書き出し直して揃えられるかを聞く。揃えられなければ Album Assembler を提案する。

## Stereo の全曲を WaveLab でまとめる

[references/stereo.md](references/stereo.md) の手順を、ユーザーの進み具合に合わせて案内する。WaveLab の操作はユーザーが行う。

1. `Pre-Master/Stereo` の File を曲順の表にし、日付と連番が最も新しいものを採用版の候補として示す。採用版はユーザーに確認する。
2. Album 全体を 1 つの 48-32 にする工程は Realtime Render、2 つ目の Montage から完成品を作る工程は Offline Render で行うよう伝える。
3. 納品する Rate と DDP の要否を聞き、必要な分だけ `Master/Stereo` に Folder を作る。
4. Render が済んだら、曲数、File 名、`afinfo` で読んだ Sample Rate と Bit Depth が Folder の Rate と合っているかを確かめる。音切れと曲の境目は、ユーザーに聴いて確かめてもらう。

## 既存の Folder を整理する

1. **調べる**: File 名、サイズ、更新日時を一覧にし、制作の流れを読み取る。`S refs <Folder>` で各 Project が参照する Audio と、すでに切れている参照を出す。`S refs <制作 Folder をまとめて置いている場所> --containing "<Folder 名>"` で、ほかの制作 Folder からの参照も調べる。最後に「未対応の形式」の件数が出たら、その分は調べられていないとユーザーに伝える。
2. **案を出す**: 読み取った制作の流れ、新しい Tree、移動の対応表、再リンクが要る箇所、判断が分かれる点を示す。全曲をまとめる工程に `.mon` と `.da3` の両方があれば、どちらを使っているかを聞き、使っていない方を `_Archive` へ移す案にする。Folder 名は、ここで確定させる。移行後に変えると再リンクが二度手間になる。
3. **計画を書く**: 作業用の一時 Folder に JSON を作る。`root` は整理する Folder、`name` は整理後の親 Folder 名で、名前を変えないなら省く。`moves` の左は今の場所、右は移動後の場所で、どちらも整理する Folder からの相対パスで書く。`pre-master/Stereo` と `pre-master` のような入れ子も、順番を気にせず書ける。

```json
{
  "root": "/path/to/Sessions/Album AT-MST",
  "name": "Artist - Album",
  "moves": {
    "MIX": "00 Received/ADM MIX",
    "solo/01 SongA AT-MST": "01 SongA 120bpm AT-MST",
    "Album.da3": "Album AT-MST/Album.da3",
    "pre-master": "Pre-Master/ADM",
    "pre-master/Stereo": "Pre-Master/Stereo",
    "mastered": "Master",
    "old": "_Archive/old"
  }
}
```

4. **確認を取る**: `S move plan.json` は計画を検査して表示するだけで、何も動かさない。対象と戻し方を示し、大切な制作データの Backup を取ったかを確認したうえで、ユーザーの了承を得る。
5. **動かす**: DAW と Mastering のアプリを閉じてもらい、`S move plan.json --apply` を実行する。スクリプトは、Project の控えを取り、移動し、全 File の識別番号とサイズを照合し、`.da3` のパスを書き換える。移動中に失敗したら自動で元に戻る。移動は済んだが `.da3` を書き換えられなかったときは、その一覧が出るので、アプリで再リンクしてもらう。
6. **参照を確かめる**: もう一度 `S refs <新しい Folder>` を実行し、手順 1 の結果と比べる。新たに見つからなくなった参照を、どの Project を開いてどの場所を指定すればよいかの表にして渡す。
7. **開いてもらう**: アプリでの再リンクと保存はユーザーが行う。全部開けたと聞いたら `S refs` をもう一度実行し、古いパスのまま保存されていないかを見る。残っていれば、再リンクして保存し直すかをユーザーに確認する。`migration-temp` は、この確認が済むまで残す。

### 元に戻す

アプリを閉じてもらい、`S undo <新しい Folder>` を実行する。

- Project は移行前の内容に戻る。戻す直前の内容は、元の Folder の `migration-temp-undone/edited` に残る。
- 移行後に足した File は消えない。移した Folder に足したものは一緒に元の場所へ戻り、新設した Folder に足したものはそのまま残る。
- 移動中に電源が落ちるなどして途中で止まったときも、`undo` で戻す。Folder 名が変わる前なら、元の Folder を指定する。
- `undo` が止まったら、表示に従って直し、もう一度実行する。「戻すものが見つからない」と出たら、移行後に変えた名前を元に戻す。「戻す先に別のものがある」と出たら、それを別の場所へ移す。`undo` は続きから再開する。Folder 名がすでに元に戻っていれば、元の Folder を指定する。

## Project を持ち出す

Pre-Master は Project の Folder の外にあるので、曲や工程の Folder だけを移すと Audio が付いてこない。別の場所へ移す、人に渡す、保管するときは、先に集める。親 Folder ごと移すときも、親の外を参照していないかを同じ手順で確かめる。

1. `S collect <持ち出す Folder>` で、Folder の外にある参照先と容量を出す。`.mon` の一覧には、読み込み元の履歴など今は使っていないものも混ざる。「Audio ではないので集めない」と出たものは、理由が分からなければ手でもコピーせず、ユーザーに確認する。
2. アプリに、外部の Audio を Project へまとめる機能があれば、それを優先する。参照も同時に書き換わる。先に Folder を丸ごと複製し、複製したほうの Project で行う。元の Folder は残す。
3. その機能がなければ、一覧を示して了承を得てから `S collect <Folder> --apply` を実行する。`Collected` に元の階層のままコピーされ、元の File は動かない。
4. 持ち出した先で開き、`Collected` を指定して再リンクし、保存してもらう。
5. `S collect <持ち出した先の Folder>` をもう一度実行し、必要な Audio が外に残っていないことを確かめる。確かめるまで元の Folder を消さない。

`refs` で読めない形式は `collect` でも集められない。アプリの機能を使う。

## 使わないものを `_Archive` へ移す

1. `S refs <親 Folder> --containing "<移すものの名前>"` で、使っている Project がないかを調べる。使われていれば移さず、どの Project が使っているかを伝える。
2. 対象と移動先を示し、ユーザーの了承を得る。元の場所が分かるよう、`_Archive/Album AT-MST/…` のように元の Folder 名を残す。
3. `mv -n` で移す。同じ名前があれば上書きせず、ユーザーに聞く。Project を移すときは、`audio` や `system.mon` など対になる Folder も一緒に移す。

`_Archive` は、容量を空けるための場所ではない。消してよいかは、ユーザーが判断する。

## 守ること

- 人から受け取った Folder に最初から `migration-temp` が入っていたら、`undo` を実行せず、ユーザーに知らせる。
- `migration-temp` を手で消したり動かしたりしない。途中で止まったときは `stage` に Audio の実体が入っている。消すのは、全 Project が開けたとユーザーが確認し、`S refs` でも移行による参照切れが残っていないと分かったあとに限る。
- Audio File の改名と、重複 File の削除は、階層の整理と同時に行わない。頼まれたら、全 Project が開けたあとに別の作業として行う。
- `move` や `undo` が「起動中のアプリがある」と表示して止まったら、ユーザーに閉じてもらう。アプリを終了させたり、検査を迂回したりしない。
- 移行後にユーザーが Project を開いて保存した Folder は、もう一度改名しない。必要なら、再リンクがやり直しになることを先に伝える。
- 用途や採用版を推測した File は、推測だと書いて確認する。使っていないと確認できないものは消さず、`_Archive` に置く。
