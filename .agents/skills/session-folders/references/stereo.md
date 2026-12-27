# Stereo の階層と手順

Stereo で EP・Album を仕上げるときの解説です。Mastering の手順は、WaveLab で全曲をまとめる場合のものです。曲を途切れさせずに続けて再生する Gapless の作品でも、曲の境目を保ったまま複数の Rate の完成品を作れます。
Atmos も一緒に扱うときの形、名前の付け方、`Pre-Master` と `_Archive` の扱い、起こりうる事象は [hierarchy.md](hierarchy.md) にあります。

## 階層

### Mix から担当する

```
Artist - Album/
├── _Archive/
├── 01 SongA 120bpm ST-MIX/
│   ├── （DAW の Project と、DAW が作る Folder）
│   ├── Demo/                    受け取った Demo と、制作途中の Demo
│   ├── Individual/              Mix に使う Vocal や Inst の Multitrack（パラデータ）
│   └── Archive/                 この曲の中で使わなくなったもの
├── 02 SongB 095bpm ST-MIX/
├── Album ST-MST/
│   ├── Album ST-MST.mon                       1 つ目の Montage。曲を並べる
│   ├── Artist - Album 48-32 270117-01.mon     2 つ目の Montage。完成品を Render する
│   ├── audio/  renderings/  system.mon/       WaveLab が使う Folder
├── Pre-Master/
│   └── Stereo/                  Mix を書き出した、Mastering 前の Stereo
└── Master/
    └── Stereo/
        ├── 48-32/
        ├── 48-24/
        ├── 44-16/
        └── DDP/
```

- **`Pre-Master`:** Mix と Mastering の間で渡す File の置き場所です。Mix を書き出した File を Pre-Master と呼び、曲 Folder の中ではなくここに置きます。Montage はここから読み込みます。
- **`Demo`、`Individual`:** Mix から担当する曲では、受け取ったものも `00 Received` ではなくここに置きます。`Individual` は、Multitrack を受け取らない曲では作りません。
- **`Archive`:** 同じ曲の古い Project や書き出しを入れます。曲 Folder ごと使わなくなったら、最上位の `_Archive` へ移します。
- **`Master`:** 納品する Rate の Folder だけを作ります。

### Stereo の Mix を受け取って Mastering だけを担当する

```
Artist - Album/
├── _Archive/
├── 00 Received/
│   ├── Stereo MIX/              受け取った Stereo の Mix。編集しない
│   └── Reference/               参考音源
├── 01 SongA 120bpm ST-MST/      1 曲だけの作業
├── Album ST-MST/                全曲をまとめる作業
├── Pre-Master/
│   └── Stereo/                  1 曲ごとの処理が済み、全曲をまとめる前の Stereo
└── Master/
    └── Stereo/
```

曲ごとの処理をしない曲は、曲 Folder を作らず、全曲をまとめる Project から `00 Received/Stereo MIX` を直接参照します。どの曲も処理しないなら、`Pre-Master` も作りません。

## Folder を作る

Mix から担当するときのコマンドです。`Individual` は Multitrack を扱う曲にだけ、`Stereo` の中は納品する Rate だけを作ります。`Archive` は入れるものができたときに作ります。

```bash
zsh -e <<'EOF'
cd "/path/to/Sessions"
mkdir "Artist - Album"
cd "Artist - Album"
mkdir -p {"01 SongA 120bpm ST-MIX","02 SongB 095bpm ST-MIX"}/{Demo,Individual}
mkdir "Album ST-MST"
mkdir -p Pre-Master/Stereo Master/Stereo/{48-24,44-16,DDP}
mkdir "_Archive"
EOF
```

Mastering だけを担当するときのコマンドです。

```bash
zsh -e <<'EOF'
cd "/path/to/Sessions"
mkdir "Artist - Album"
cd "Artist - Album"
mkdir -p "00 Received/"{"Stereo MIX",Reference}
mkdir "01 SongA 120bpm ST-MST" "02 SongB 095bpm ST-MST"
mkdir "Album ST-MST"
mkdir -p Pre-Master/Stereo Master/Stereo/{48-24,44-16,DDP}
mkdir "_Archive"
EOF
```

## Audio の流れ

```
Mix から         NN SongX ST-MIX → Pre-Master/Stereo → Album ST-MST → Master/Stereo
Mastering だけ   00 Received/Stereo MIX → NN SongX ST-MST → Pre-Master/Stereo → Album ST-MST → Master/Stereo
```

## WaveLab で全曲をまとめる手順

```
Pre-Master → 1 つ目の Montage →（Realtime Render）→ Album 全体の 48-32 → 2 つ目の Montage →（Offline Render）→ 48-32、48-24、44-16、DDP
```

WaveLab の Audio Montage を、ここでは Montage と書きます。Render は、Montage を Audio File や DDP に書き出すことです。

Album 全体を一度 1 つの Audio File に固定すると、どの完成品も同じ音と同じ曲間から Render できるので、Gapless の作品を効率よく仕上げられます。この工程は、WaveLab の Offline Render が不安定になりやすいので、Realtime Render で行います。

### 1. 曲を並べる

1. `Album ST-MST.mon` を作り、各曲の採用版の Pre-Master を曲順に並べます。
2. 曲の長さ、曲間、Fade を確定させ、曲の境目に CD Track Marker を置きます。
3. 曲名、Artist 名、作品名などを CD-Text や Metadata に入力します。
4. Album 全体の Mastering の処理を仕上げます。

### 2. Album 全体を Realtime Render する

1. Render の範囲を Montage 全体にし、1 つの File にまとめます。
2. 形式を 48kHz / 32bit float にし、Dither を切ります。
3. **Realtime Render** を選びます。この工程では Offline Render を使いません。
4. Render の結果から新規 Audio Montage を作る設定（Create Audio Montage from Result）を有効にします。項目の名前と場所は、WaveLab のバージョンで違うことがあります。
5. File 名は `Artist - Album 48-32 270117-01` とします。

### 3. 2 つ目の Montage を確かめる

Render が終わると、48-32 の File が入った新しい Montage が開きます。`Album ST-MST` に、Render した File と同じ名前で保存します。完成品を Render する前に、次の点を確かめます。

- 最初から最後まで通して聴き、音切れ、Click、Noise がない
- CD Track Marker の位置と、CD-Text や Metadata が 1 つ目の Montage と同じになっている
- Master Section などに 1 つ目の Montage の処理が残り、二重にかかっていない

### 4. 完成品を Render する

2 つ目の Montage から、Rate に合わせて Dither を変えながら Render します。ここは Offline Render で構いません。

| 完成品 | Sample Rate | Bit Depth | Dither | 単位 |
|---|---|---|---|---|
| `48-32` | 48kHz | 32bit float | なし | 曲ごと |
| `48-24` | 48kHz | 24bit | 24bit | 曲ごと |
| `44-16` | 44.1kHz | 16bit | 16bit | 曲ごと |
| `DDP` | 44.1kHz | 16bit | 16bit | 全曲で 1 組 |

- Dither は最後に 1 回だけかけます。44.1kHz の完成品では、Sample Rate Conversion のあとにかけます。
- Render 先は `Master/Stereo` の中の、Rate に合う Folder にします。`renderings` に Render したときは、確認が済んだ完成品だけを `Master/Stereo` へ移します。
- DDP は CD の Press 工場に渡すデータです。`Artist - Album DDP 270117-01` という Folder に Render します。中の File は規格で名前が決まっているので、改名も追加もしません。送るときは Folder ごと ZIP にします。
- 曲ごとの File は、曲の境目を続けて再生し、途切れや Click がないことを確かめます。

## 修正があったとき

Pre-Master の差し替えや、曲間、曲順、CD-Text、Metadata の修正は、1 つ目の Montage で行います。Album 全体を Realtime Render し直し、2 つ目の Montage も新しい連番で作り直します。2 つ目の Montage だけを直すと、1 つ目の Montage と内容が食い違います。

Rate や Dither だけを変えるときは、2 つ目の Montage から Render し直します。

## 注意すること

- WaveLab は、読み込んだ Pre-Master や Render した 48-32 を `audio` へコピーすることがあります。Montage がそのコピーを直接使うので、同じ File が `Pre-Master` や `renderings` にあっても消しません。
- Album 全体の 48-32 は、2 つ目の Montage が参照する中間 File です。`Master` には移しません。
- 新しい 48-32 に切り替えたあとの古い 48-32 と Montage は、`refs` で使われていないことを確かめてから `_Archive` へ移します。
