# ADM の制作 Folder の階層

Dolby Atmos の ADM と Stereo を一緒に扱う、EP・Album の制作 Folder の解説です。
曲名は `SongA`、`SongB`、作品名は `Album`、Artist 名は `Artist` で表します。

## 基本形

```
Artist - Album/
├── _Archive/                    もう使わないが、とっておくもの
├── 00 Received/                 受け取ったもの。編集しない
│   ├── 2mix/                    Stereo の 2mix
│   ├── ADM MIX/                 Atmos の Mix（ADM BWF）
│   └── Reference/               参考音源、確認用の Binaural
├── 01 SongA 120bpm AT-MST/      1 曲だけの作業
├── 02 SongB 095bpm AT-MST/
├── Album AT-MST/                全曲をまとめる作業（Atmos）
│   └── Album AT-MST.mon         WaveLab の場合。Album Assembler なら .da3
├── Album ST-MST/                全曲をまとめる作業（Stereo）
│   └── Album ST-MST.song
├── Pre-Master/                  工程の間で渡す File。各 Project はここを参照する
│   ├── ADM/                     1 曲ごとの処理が済み、全曲をまとめる前の ADM
│   └── Stereo/                  ADM と同じ時点の Stereo
└── Master/                      完成品だけ
    ├── ADM/
    ├── BIN/
    └── Stereo/
```

## 名前の付け方

| 対象 | 形 | 例 |
|---|---|---|
| 親 Folder | `Artist - Album` | `Artist - Album` |
| 曲 Folder | `曲順 曲名 BPM 工程` | `01 SongA 120bpm AT-MST` |
| 全曲をまとめる Folder | `作品名 工程` | `Album AT-MST` |
| Pre-Master | `曲順 曲名 pre-master 年月日-連番` | `01 SongA pre-master 270115-01.wav` |
| 完成品 | `曲順 Artist - 曲名 Mastered Rate 年月日-連番` | `01 Artist - SongA Mastered 48-24 270115-01.wav` |

工程は、形式（`ST` は Stereo、`AT` は Dolby Atmos）と作業（`MIX`、`MST`）を組み合わせて書きます。BPM が分からなければ省きます。連番は日付ごとに `01` から始めます。

## 置き場所の決め方

上から順に当てはめ、最初に合った場所に置きます。

1. ほかの人から届いたまま手を加えていない → `00 Received`
2. 納品や配信に出せる → `Master`
3. 全曲を並べて扱う Project → `Album AT-MST` か `Album ST-MST`
4. ある工程で書き出し、次の工程の Project が読み込む Audio File → `Pre-Master`
5. 1 曲だけを扱う Project と、その中でしか使わない書き出し → 番号付きの曲 Folder
6. もう使わないが消す判断ができない → `_Archive`

階層を分ける軸は「受け取ったものか、作業中のものか、完成品か」「1 曲か、全曲か」「Atmos か、Stereo か」の順です。

## `Pre-Master` の扱い

工程の間で受け渡す Audio File を Pre-Master と呼びます。`Pre-Master` に 1 つだけ置き、Project へコピーせずに参照します。こうすると、同じ File が Project ごとに増えず、どれが最新かを 1 か所で確かめられます。受け取った File も同じで、`00 Received` を直接参照します。

- **読み込み時のコピー:** アプリの設定によっては、読み込みや保存のときに Audio File が Project の `Media` や `audio` へコピーされます。最初の 1 曲を読み込んだら、Project の中に同じ File のコピーが増えていないか確かめます。
- **減らせない分:** WaveLab で ADM を開いた曲では、Bed と Object が `audio` に分けて書き出されることがあります。Project が直接使うので、消しません。
- **上書きしない:** 複数の Project が同じ File を参照します。直した版は日付と連番を進めて書き出し、参照先を切り替えます。
- **消す前に確かめる:** 古い版を片付けるときは、`refs` でどの Project も使っていないことを確かめます。
- **持ち出すとき:** Project は Folder の外を参照しているので、曲や工程の Folder だけを移すと開けません。`collect` で集めてから移します。

## `_Archive` の扱い

もう使わないが、とっておきたいものを 1 か所に集めます。工程ごとに `Archive` を作ると、作業中の Folder に古いものが混ざり、探す場所も増えるためです。先頭の `_` は、制作の本流ではない印です。Finder の名前順では `00 Received` より上に並びます。

- **入れるもの:** 使わなくなった Project、採用しなかった書き出し、旧版の完成品、収録から外れた曲。
- **中の分け方:** `_Archive/Album AT-MST/` のように、元の Folder 名を残します。
- **入れないもの:** 受け取った Mix の古い版は `00 Received` に残します。受け取った履歴になり、曲の Project が参照していることもあるためです。
- **移す前に確かめること:** どの Project も参照していないことを `refs` で確かめます。使用中のものを移すと、参照が切れます。

## 音源の流れ

```
Atmos     00 Received/ADM MIX → NN SongX AT-MST → Pre-Master/ADM    → Album AT-MST → Master/ADM → Master/BIN
Stereo    00 Received/2mix    → NN SongX ST-MST → Pre-Master/Stereo → Album ST-MST → Master/Stereo
```

Atmos は、曲ごとの工程と全曲をまとめる工程でアプリや Project が分かれます。1 つの Project にまとめようとせず、置き場所で区別します。曲ごとの工程が要らない曲は、曲 Folder を作らず、全曲をまとめる Project から `00 Received` を直接参照します。

## 全曲をまとめる工程で使う Atmos のアプリ

| 条件 | アプリ | 置くもの |
|---|---|---|
| 全曲の fps と Bed 構成が同じ | WaveLab の Atmos モードか、Dolby Atmos Album Assembler | WaveLab なら `Album AT-MST.mon` と `system.mon/`、Album Assembler なら `Album AT-MST.da3` |
| どちらかが違い、揃えられない | Dolby Atmos Album Assembler | `Album AT-MST.da3` |

WaveLab は、fps と Bed 構成が同じ曲しか 1 つにまとめられません。曲ごとに Mix の担当者が違うと、受け取る ADM の fps や Bed 構成が揃わないことがあります。制作の最初に全曲の fps と Bed 構成を決めておき、違う曲は曲ごとの工程で揃えます。

どちらを使っても、入力は `Pre-Master/ADM`、完成品は `Master/ADM` で変わりません。途中で乗り換えたら、使わなくなった Project を `_Archive` に移します。

## 案件に合わせた変え方

| 案件 | 変え方 |
|---|---|
| Stereo だけ | `Album AT-MST` を作らない。`Pre-Master` と `Master` の中の `ADM` と `BIN` も作らない |
| Atmos だけ | `Album ST-MST` を作らない。`Pre-Master` と `Master` の中の `Stereo` も作らない |
| Mix から担当する | 曲 Folder を `01 SongA 120bpm ST-MIX` にする。受け取ったものがなければ `00 Received` を省く |
| 同じ曲に Stereo と Atmos の両方の作業がある | `01 SongA 120bpm ST-MIX` と `01 SongA 120bpm AT-MIX` を並べる |
| Single 1 曲 | 親 Folder は作らない。曲 Folder と、完成品の `Artist SongA Master` を並べる |
| Compilation | 曲 Folder に `01 ArtistA SongA 120bpm AT-MST` と Artist 名を入れる |
| 複数の Sample Rate で納品する | `Stereo/48-24`、`Stereo/44-16` のように分ける |

## 起こりうる事象

「実例」は、実際の制作や Folder の整理で起きたことです。「予測」は、まだ起きていないが備えておくことです。

### 制作中

| 事象 | 区分 | 対応 |
|---|---|---|
| Mix の差し替えが届く | 予測 | `00 Received` に日付違いで追加し、古い版は残す。曲の Project で差し替え、`Pre-Master` に新しい版を書き出す |
| 曲順が変わる | 予測 | 番号を変えると絶対パスの参照が切れる。曲順の確定まで番号を付けないか、確定後に `move` でまとめて変える |
| 曲が増える、収録から外れる | 予測 | 増えた曲は Folder を足す。外れた曲は番号を外し、`_Archive` へ移す |
| 1 曲だけ先行配信する | 予測 | `Master/Single` を作って置き、Album 版と混ぜない |
| Inst や Vo+1 などの別版が要る | 予測 | 同じ `Pre-Master` と `Master` に置き、File 名の `Mastered` の部分を `Inst` や `Vo+1` に変えて区別する |
| Atmos から Stereo を作る | 実例 | 書き出した 2.0 は `Pre-Master/Stereo` に置く。以後は Stereo と同じ流れで進める |
| Bed 構成が曲によって違う | 実例 | 7.1.2 と 7.1 の曲が混ざると、WaveLab ではまとめられない。`beds` で受け取り時に調べ、曲ごとの工程で揃える。揃えられなければ Album Assembler を使う |
| fps が曲によって違う | 予測 | 受け取り時にアプリで確認し、Mix の担当者に揃えた書き出しを頼む。揃えられなければ Album Assembler を使う |
| Project の Folder が膨らむ | 予測 | 読み込み時にコピーされていないかを確かめ、`Pre-Master` を参照するよう切り替える。切り替えて保存したあとで、余分なコピーを片付ける |
| 曲や工程の Folder だけを別の場所へ移す | 予測 | 外にある Pre-Master を `collect` で集めてから移し、移した先で再リンクする |
| 曲ごとの工程で複数のアプリを使う | 実例 | 曲 Folder の中にアプリ名の Folder を作る。DAW の書き出し先が `~/Downloads` のままになっていないか確認する |
| 配信後に修正版を作る | 予測 | `Master` の中身を最新版に差し替え、旧版は `_Archive/Master` に移す |
| 書き出し後に同じ名前で上書きする | 実例 | File 名の日付と更新日時がずれ、どの版か分からなくなる。上書きせず、日付と連番を進める |

### 整理するとき

| 事象 | 区分 | 対応 |
|---|---|---|
| Project が Audio を絶対パスで参照している | 実例 | 移動後に再リンクが要る。`refs` で先に洗い出す |
| 相対パスで曲 Folder の外を参照している | 実例 | 曲 Folder の深さが変わると切れる。同じく再リンクする |
| 整理の前から切れている参照がある | 実例 | 整理前の `refs` の結果を残し、移行の失敗と区別する |
| 開けたのに古いパスが残っている | 実例 | アプリが近くの File を自動で見つけたか、Audio が抜けたまま開いた可能性がある。音が鳴ることを確かめ、上書き保存する |
| 参照先が `~/Downloads` にある | 実例 | 元の File が消えると開けなくなる。Project の Folder に入れ直すかをユーザーに確認する |
| 同じ中身の File が複数の工程にある | 実例 | 工程ごとに別の Project が使っていることがある。整理と同時に消さない |
| 採用されたか分からない新しい書き出しがある | 実例 | 曲 Folder に残し、採用版をユーザーに確認する |
| 作業の途中でアプリが起動する | 実例 | 保存でパスが書き戻されるおそれがある。`move` が調べるのは開始時だけなので、終わるまでアプリを開かないようユーザーに頼む |
| 大文字と小文字だけが違う名前に変える | 実例 | APFS の既定では同じ名前とみなされる。`move` は一時的な場所を経由するので、計画にそのまま書ける |
| 濁点や半濁点を含む名前が一致しない | 予測 | 見た目が同じでも文字コードの並びが違うことがある。`refs` と `move` は正規化して比べる |
| ほかの制作 Folder から参照されている | 予測 | `refs --containing` で調べ、相手の Project も再リンクの表に入れる |
| 別の Mac で開く | 予測 | ボリューム名とユーザー名が同じなら絶対パスも通る。違えば再リンクする |
| iCloud や Dropbox の同期中に動かす | 予測 | 実体がクラウドにしかない File が混ざる。同期が終わり、実体が手元に揃ってから動かす |

## Project 形式ごとの参照

| 形式 | アプリ | 参照の持ち方 | `refs` |
|---|---|---|---|
| `.da3` | Dolby Atmos Album Assembler | テキスト、絶対パス | 読める。`move` が書き換える |
| `.rpp` | REAPER | テキスト、絶対または相対パス | 読める |
| `.song`、`.project` | Studio One、Studio Pro | ZIP 内の XML、絶対パス | 読める |
| `.mon` | WaveLab | バイナリ、絶対と相対の両方 | おおよそ読める。読み込み元の履歴も混ざる |
| `.logicx`、`.ptx`、`.als`、`.cpr` など | そのほか | 形式ごとに違う | 読めない。開いて確かめる。`--containing` では件数だけが出る |
