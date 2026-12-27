# Dolby Atmos（ADM）の階層と手順

Dolby Atmos で EP・Album を仕上げるときの解説です。Atmos は作品の形式、ADM はその Master に使う File（ADM BWF）を指します。Stereo も一緒に扱うときの形、名前の付け方、`Pre-Master` と `_Archive` の扱いは [hierarchy.md](hierarchy.md) にあります。

## 階層

```
Artist - Album/
├── _Archive/
├── 00 Received/                 受け取ったもの。編集しない
│   ├── ADM MIX/                 Atmos の Mix（ADM BWF）
│   └── Reference/               参考音源、確認用の Binaural
├── 01 SongA 120bpm AT-MST/      1 曲だけの作業
├── 02 SongB 095bpm AT-MST/
├── Album AT-MST/                全曲をまとめる作業
│   └── Album AT-MST.mon         WaveLab の場合。Album Assembler なら .da3
├── Pre-Master/
│   └── ADM/                     1 曲ごとの処理が済み、全曲をまとめる前の ADM
└── Master/
    ├── ADM/
    └── BIN/
```

Mix から担当するときは、曲 Folder を `01 SongA 120bpm AT-MIX` にします。

## Folder を作る

```bash
zsh -e <<'EOF'
cd "/path/to/Sessions"          # 制作 Folder を作る場所
mkdir "Artist - Album"          # 既にあればここで止まる
cd "Artist - Album"
mkdir -p "00 Received/"{"ADM MIX","Reference"}
mkdir "01 SongA 120bpm AT-MST" "02 SongB 095bpm AT-MST"
mkdir "Album AT-MST"
mkdir -p Pre-Master/ADM Master/{ADM,BIN}
mkdir "_Archive"
EOF
```

## Audio の流れ

```
00 Received/ADM MIX → NN SongX AT-MST → Pre-Master/ADM → Album AT-MST → Master/ADM → Master/BIN
```

曲ごとの工程と全曲をまとめる工程で、アプリや Project が分かれます。1 つの Project にまとめようとせず、置き場所で区別します。曲ごとの工程が要らない曲は、曲 Folder を作らず、全曲をまとめる Project から `00 Received` を直接参照します。

## 全曲をまとめる工程で使う Atmos のアプリ

| 条件 | アプリ | 置くもの |
|---|---|---|
| 全曲の Frame Rate（fps）と Bed 構成が同じ | WaveLab の Atmos モードか、Dolby Atmos Album Assembler | WaveLab なら `Album AT-MST.mon` と `system.mon/`、Album Assembler なら `Album AT-MST.da3` |
| どちらかが違い、揃えられない | Dolby Atmos Album Assembler | `Album AT-MST.da3` |

WaveLab は、fps と Bed 構成が同じ曲しか 1 つにまとめられません。曲ごとに Mix の担当者が違うと、受け取る ADM の fps や Bed 構成が揃わないことがあります。制作の最初に全曲の fps と Bed 構成を決めておき、違う曲は曲ごとの工程で揃えます。

どちらを使っても、入力は `Pre-Master/ADM`、完成品は `Master/ADM` で変わりません。途中で乗り換えたら、使わなくなった Project を `_Archive` に移します。

## Atmos で起こりうる事象

形式に関係なく起こるものは [hierarchy.md](hierarchy.md) にあります。

| 事象 | 区分 | 対応 |
|---|---|---|
| Atmos から Stereo を作る | 実例 | 書き出した 2.0 は `Pre-Master/Stereo` に置く。以後は Stereo と同じ流れで進める |
| Bed 構成が曲によって違う | 実例 | 7.1.2 と 7.1 の曲が混ざると、WaveLab ではまとめられない。`beds` で受け取り時に調べ、曲ごとの工程で揃える。揃えられなければ Album Assembler を使う |
| fps が曲によって違う | 予測 | 受け取り時にアプリで確認し、Mix の担当者に揃えた書き出しを頼む。揃えられなければ Album Assembler を使う |

## 注意すること

- **減らせない分:** WaveLab で ADM を開いた曲では、Bed と Object が `audio` に分けて書き出されることがあります。Project が直接使うので、消しません。
