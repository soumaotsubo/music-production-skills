# 命名規則

`[ ]` は省ける部分です。`NN` は 2 桁の曲順、`YYMMDD` は年月日、`RR` は 2 桁の連番を表します。

## 早見表

| 対象 | 形 | 例 |
|---|---|---|
| アイデア | `YYMMDD BPMbpm[ Project]` | `260103 073bpm Project` |
| Demo | `YYMMDD-RR [ArtistName - SongTitle ][BPMbpm ][説明 ]DEMO` | `250101-01 ArtistName - SongTitle DEMO` |
| 曲の Project | `ArtistName SongTitle BPMbpm 工程 vNN` | `ArtistName SongTitle 126bpm ST-MIX v03` |
| Pre-Master | `[NN ][ArtistName - ]SongTitle pre-master[-AD][ 状態] YYMMDD-RR` | `01 SongTitle pre-master 250101-01` |
| 完成品 | `[NN ]ArtistName - SongTitle 状態 Rate YYMMDD-RR` | `01 ArtistName - SongTitle Mastered 48-24 250101-01` |
| Album 全体の中間 File | `ArtistName - Album 48-32 YYMMDD-RR` | `ArtistName - Album 48-32 250101-01` |
| DDP の Folder | `ArtistName - Album DDP YYMMDD-RR` | `ArtistName - Album DDP 250101-01` |

## 工程

| 形式 | 作業 | 表記 |
|---|---|---|
| なし | Arrange | `ARR` |
| なし | Remix | `REMIX` |
| なし | Vocal 録音 | `REC-Vo` |
| なし | Vocal 編集 | `EDIT-Vo` |
| Stereo | Mix | `ST-MIX` |
| Stereo | Mastering | `ST-MST` |
| Dolby Atmos | Mix | `AT-MIX` |
| Dolby Atmos | Mastering | `AT-MST` |
| Binaural | Rendering | `BIN-REN` |

`REMIX` は、原曲がある点で `ARR` と区別します。`EDIT-Vo` は、`REC-Vo` のあとの Pitch や Timing の編集です。

## アイデア

案件になっていないスケッチは、制作 Folder を置く場所に `ID/` を作って集めます。日付は作り始めた日です。BPM も決まっていなければ `260103 Project` とします。連番と工程は付けません。曲名が付いたら `ID/` から出し、曲の Project の形に直します。

## Demo

Arrange の段階で書き出した File に使います。Project の Folder には使いません。

| 決まっていること | 例 |
|---|---|
| Artist 名と曲名 | `250101-01 ArtistName - SongTitle DEMO` |
| Artist 名だけ | `250101-01 ArtistName 087bpm DEMO` |
| どちらも未定 | `250101-01 087bpm Hi-fi DEMO` |

曲名が決まったあとも、日付を先頭に置きます。こうすると、同じ曲の Demo が日付順に並びます。

## 曲の Project

| 決まっていること | 例 |
|---|---|
| Artist 名だけ | `ArtistName Song 078bpm ARR v01` |
| 案件名だけ | `ProjectName ARR v01` |
| 曲名だけ | `SongTitle 128bpm EDIT-Vo v01` |
| どれも未定 | `ID/260812 126bpm Project` |

映像やイベントの音楽のように曲単位でない案件は、案件名を Artist 名の位置に置きます。

## 複数の曲をまとめる Folder

EP や Album は、親 Folder を `Artist - Album` とします。中の Folder では、Artist 名と版を省きます。

```
Artist - Album/
├── 01 SongA 120bpm AT-MST
├── 02 SongB 095bpm AT-MST
├── Album AT-MST
├── Album ST-MST
├── Pre-Master
└── Master
```

Compilation では、曲の Folder に `01 ArtistA SongA 120bpm AT-MST` と Artist 名を入れます。

作品としてまとまっていない曲を、同じ Artist から続けて依頼される場合は、親 Folder を Artist 名だけにします。中の Folder でも、Artist 名を省きません。

```
ArtistName/
├── ArtistName SongA 125bpm ST-MIX
├── ArtistName SongB 080bpm ARR
└── ArtistName Single ST-MST
```

## Pre-Master

次の工程に渡す、Mastering 前の File です。Mix を書き出した File も、曲ごとの処理が済んだ File も、Stereo と Atmos のどちらでも同じ形にします。

`pre-master` は DAW の中だけで書き出したもの、`pre-master-AD` はアナログ機材を通したものです。EP や Album の親 Folder の外に置くときは、`ArtistName - SongTitle pre-master 250101-01` のように Artist 名を入れます。

Rate は、Sample Rate と Bit Depth を `48-32` のように並べた表記です。Stereo の Pre-Master は `48-32` だけを使うので、Rate は書きません。

## 完成品

| 状態 | 意味 |
|---|---|
| `Mastered` | 通常版 |
| `Inst` | Instrumental |
| `Vo-1` | Lead Vocal を 1dB 下げた版 |
| `Vo+1` | Lead Vocal を 1dB 上げた版 |

| Rate | 用途 |
|---|---|
| `48-32` | Master |
| `48-24` | 配信 |
| `44-16` | CD |

Single、Album、Compilation で同じ形を使います。同じ日付で複数の Rate が並ぶので、完成品には必ず Rate を書きます。Dither の有無と BPM は書きません。DDP の Folder の中の File は、規格で名前が決まっているので改名しません。

1 曲だけの案件では、完成品の Folder を `ArtistName SongTitle Master` とし、中を Rate ごとに分けます。Folder 名には日付を付けず、中身を最新に保ちます。

```
ArtistName SongTitle Master/
├── 48-32/
├── 48-24/
└── 44-16/
```

## 共通の決まり

- **区切り:** ` - `（前後に空白）は、Artist 名と曲名の境目にだけ使います。曲順のあとにはハイフンを置きません。空白のないハイフンは、`Re-Birth` や `Vo-1` のように自由に使えます。
- **BPM:** 3 桁にそろえ、必ず `bpm` を付けます。途中で Tempo が変わる曲は、代表の値を書きます。
- **日付:** `YYMMDD` の 6 桁で、File を書き出した日を書きます。
- **連番:** 日付ごとに `01` から始めます。同じ日に書き出し直したときだけ進めます。`pre-master` と `pre-master-AD` は続きの番号にします（`01` と `02`）。同じ版から作った完成品は、状態や Rate が違っても同じ番号にします。
- **大文字と小文字:** 同じ Artist 名は、すべての Folder で同じ表記にします。
