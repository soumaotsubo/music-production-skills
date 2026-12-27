---
name: file-naming
description: 音楽制作の Project Folder、Demo、Pre-Master、Master などの完成品の名前を、命名規則に沿って付ける、または直す案を作る。「このフォルダー名を規則に合わせて」「命名規則に沿ってリネームして」「Pre-Master の名前を付けて」「マスターのファイル名を直して」「この名前で合ってる？」「プロジェクト名を統一して」「この Folder 名を規則に合わせて」「Master の File 名を直して」と頼まれたときに使う。
---

# 制作データの名前の付け方

規則は [references/naming-rules.md](references/naming-rules.md) にある。先に読む。

`AGENTS.md` や `CLAUDE.md` など、ユーザーの指示 File に別の規則があれば、そちらを優先する。Stem や Multitrack の改名は対象外とし、`stem-sorting` が使えればそれに任せる。

## 進め方

まず変更案を出す。改名は、頼まれたときにだけ、案の了承を得てから行う。分からない項目があっても作業を止めて聞かず、下の表の扱いで決めて「要確認」に挙げる。

| 分からないもの | 扱い |
|---|---|
| 工程 | 省く |
| 版（`vNN`） | `v01` を付ける。複数曲をまとめる親 Folder の中では省く |
| BPM | 省く |
| Artist 名 | 曲名を先頭に置く |
| 曲名 | `Song` と置く |
| Artist 名も曲名もない | `ID/YYMMDD BPMbpm Project` の形にする。BPM も分からなければ `ID/YYMMDD Project` とする |
| Rate（完成品） | `48-24` とする |

工程が分からなくて省いたときなど、推測や省略をしたものはすべて「要確認」に挙げる。規則から外れた名前にも理由があるかもしれないので、誤りと決めつけない。

## 古い書き方からの変換

| 古い書き方 | 新しい書き方 |
|---|---|
| `StMIX`、`StMST` | `ST-MIX`、`ST-MST` |
| `AtMIX`、`AtMST` | `AT-MIX`、`AT-MST` |
| `VoREC` | `REC-Vo` |
| `Artist 126 Title` | `Artist Title 126bpm` |
| `(YYMMDD)` の付いた Project 名 | 日付を消し、`vNN` にする |
| `01 - Artist` | `01 Artist` |
| `(Mastered)` | `Mastered` |
| `2mix`、`2MIX`、`2mix-AD` | `pre-master`、`pre-master-AD`。Artist 名と BPM は、親 Folder の中では省く |

Artist 名と曲名の間にある 60〜200 の数字は、`087` のように 0 で始まるものも含めて BPM とみなす。範囲外の数字や、案件名と曲名に含まれる数字（`ProjectName 2027`、`SongTitle 2.0`）は残す。BPM か名前の一部か迷うものは「要確認」に挙げる。

## 出力

前置きは書かず、当てはまる見出しだけを出す。

```markdown
| 現在 | 変更後 |
|---|---|
| ArtistName 126 SongA StMIX (250101) | ArtistName SongA 126bpm ST-MIX v01 |
| 01 - ArtistName - SongB Mastered 250929-01 | 01 ArtistName - SongB Mastered 48-24 250929-01 |

**変更不要**
- ArtistName SongC 125bpm ST-MIX v01

**要確認**
- `ArtistName SongA`: 日付を `v01` に置き換えた
- `SongB`: Rate が分からないので `48-24` とした
```

Project が参照している File や Folder を改名すると、参照が切れる。先にそのことを伝え、制作 Folder なら `session-folders` が使えればそれで動かす。
