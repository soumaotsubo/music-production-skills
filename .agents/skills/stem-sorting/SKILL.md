---
name: stem-sorting
description: Stem など、Multitrack の Audio File の名前を統一し、Vocal、Drums、Bass、Effect、楽器の種類別の Folder に分ける。「ステムを整理して」「パラデータを仕分けて」「マルチトラックの名前を統一して」「トラックをリネームして」「wav ファイルを種類別に分けて」「Stem を整理して」「Multitrack を仕分けて」と頼まれたときに使う。
---

# Stem の整理

受け取った Stem や Multitrack を、次の形に揃える。Mix を始める前の素材に使う。

```
VO Lead/   Lead Vocal
VO Cho/    Chorus
DR/        Drums
BASS/      Bass
FX/        Effect
IN/        そのほかの楽器
```

`AGENTS.md` や `CLAUDE.md` など、ユーザーの指示 File に別の分け方や名前の規則があれば、そちらを優先する。Project や Pre-Master、Master の名前は対象外とし、`file-naming` が使えればそれに任せる。

## 名前の形

| 種類 | 形 | 例 |
|---|---|---|
| Lead Vocal | `VO Lead 番号[ 補足]` | `VO Lead 2 Octave.wav` |
| Chorus | `VO Cho 番号[ 補足]` | `VO Cho 1 L.wav` |
| Drums | `DR パーツ 番号` | `DR Snare Top 1.wav` |
| Bass | `BASS 番号[ 補足]` | `BASS 1 DI.wav` |
| Effect | `FX 種類 番号` | `FX Delay Long 1.wav` |
| 楽器 | `IN 楽器[ 奏法] 番号[ 補足]` | `IN EG Solo 1.wav` |

- **Drums のパーツ:** `Kick`、`Snare Top`、`Snare Bottom`、`HiHat`、`Tom`、`Floor Tom`、`Overheads`、`Room`
- **楽器:** `AG`（Acoustic Guitar）、`EG`（Electric Guitar）、`Piano`、`Synth`。ほかの楽器は、`Strings` のように英語の名前をそのまま使う。
- **補足:** `DI`、`DT`（Double Track）、`Dub`、`Harm`、`Octave`、`Sample`、`L`、`R`。`L` と `R` は必ず最後に置く。

## 元の名前からの見分け方

大文字と小文字を区別しない。`octabe` のような打ち間違いや、ローマ字の日本語も読み取る。

| 元の名前に含まれる語 | 分け方 |
|---|---|
| lead、vocal、vox、mero、メロ、sabi、サビ、ochi、落ちサビ | `VO Lead` |
| backing、BV、chorus、hamori、ハモリ | `VO Cho`（`lead` や `sabi` を含んでいても、こちらを優先する） |
| kick、BD | `DR Kick` |
| snare T、snare top / snare B、snare bottom | `DR Snare Top` / `DR Snare Bottom` |
| HH、hihat / tom / F tom、floor | `DR HiHat` / `DR Tom` / `DR Floor Tom` |
| OH、overhead / room | `DR Overheads` / `DR Room` |
| bass | `BASS` |
| delay、hassin、発振、tobi、飛び、crescendo、mute、shoegaze、shimmer | `FX`。`Delay Long` のような細かい種類は残す |
| acoustic guitar / electric guitar、EGtr / slide guitar / guitar solo | `IN AG` / `IN EG` / `IN EG Slide` / `IN EG Solo` |
| piano / synth | `IN Piano` / `IN Synth` |

`sabi` や `intro` のような曲の Section を示す語は、新しい名前に残さない。`solo` だけのように歌か楽器か分からないものは、推測で決めずに聞く。例は [references/examples.md](references/examples.md) にある。

## 番号の付け方

- 番号より前が同じ名前のものごとに `1` から始め、元の名前の順に付ける。`FX Delay` と `FX Delay Long` は別に数える。`2` と `10` は数の大きさで並べる。
- `_L` と `_R`、` L` と ` R` だけが違う File は左右の組なので、同じ番号にする。左右のない同じ名前の File があれば、それも同じ番号にする。
- `(2)` が付いた File は別の Track として扱い、別の番号にする。
- `Kick In_20` の `20` のように、DAW が付けた Track 番号は使わない。

## 進め方

`S` は `python3 "<この Skill の Folder>/scripts/stem_sort.py"` を表す。実行するときは、この Skill の絶対パスに置き換える。

1. **対象を確かめる**: Folder の中を一覧にする。DAW の Project が使っている `Audio Files` や `Media` は対象にしない。改名すると参照が切れるので、書き出した Stem か、読み込む前の素材だけを扱う。
2. **分ける**: WAV、AIFF、FLAC のすべての File について、種類と新しい名前を決める。ほかの形式の File は動かさず、あったことだけを伝える。
3. **計画を書く**: 作業用の一時 Folder に JSON を作る。`root` は対象の Folder、`moves` の左は今の場所、右は移動後の場所で、どちらも対象の Folder からの相対パスで書く。

```json
{
  "root": "/path/to/Stems",
  "moves": {
    "Vocal 1.wav": "VO Lead/VO Lead 1.wav",
    "OH_20 L.wav": "DR/DR Overheads 1 L.wav",
    "OH_20 R.wav": "DR/DR Overheads 1 R.wav"
  }
}
```

4. **確認を取る**: `S move plan.json` は計画を検査して表示するだけで、何も動かさない。計画に入っていない File も表示する。種類の判断に迷ったものを挙げ、大切な制作データの Backup を取ったかを確認したうえで、ユーザーの了承を得る。
5. **動かす**: `S move plan.json --apply` を実行する。コピーではなく移動し、途中で失敗したら自動で元に戻る。
6. **報告する**: 種類ごとの件数、左右の組、動かさなかった File を伝える。

元に戻すには `S undo <Folder>` を実行する。移動の記録は、対象の Folder の `stem-sorting-log.json` に残る。記録があると、同じ Folder を続けて整理できない。結果をユーザーに確かめてもらってから、記録をゴミ箱へ移す。移したあとは元に戻せない。人から受け取った Folder に最初からこの File があれば、`undo` を実行せず、ユーザーに知らせる。

## 中身の確認

名前と中身が合っているかを確かめてほしいと頼まれたときだけ、[references/audio-check.md](references/audio-check.md) を読んで行う。
