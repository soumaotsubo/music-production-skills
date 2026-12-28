# このリポジトリについて

音楽制作の File と Folder を整理する Agent Skills。エージェントがユーザーに代わってインストールし、使うための手順をここに置いています。概要、制約、機密情報の扱い、免責は `README.md` にある。

- Skill の本体は `.agents/skills/<name>/SKILL.md` にある。作業の手順と判断は、使う Skill の `SKILL.md` に従う。
- `.claude/skills/` は本体への symlink、`.claude-plugin/` は Claude Plugin の定義。

# インストール

- MUST: インストールの前に、`README.md` の「機密情報」と「免責」をユーザーに伝えてください。
- MUST: 次の 2 つの方法のうち、どちらか一方だけを使ってください。両方でインストールすると、同じ Skill が二重に読み込まれます。すでに片方で入っていないかを先に確かめてください。
- macOS と Python 3.9 以降が必要。Python がなければ、ユーザーに `xcode-select --install` を案内する。

## Claude Code

ユーザーに次を入力してもらいます。

```text
/plugin install music-production-skills --marketplace soumaotsubo/music-production-skills
```

Claude Code 2.1.275 より前のバージョンでは、次の 2 つを順に入力してもらいます。

```text
/plugin marketplace add soumaotsubo/music-production-skills
/plugin install music-production-skills@music-production-skills
```

## ほかのエージェント

Node.js が必要。

```bash
npx skills add soumaotsubo/music-production-skills -g
```

1 つだけインストールするときは、`-s` に Skill の名前を指定する。

```bash
npx skills add soumaotsubo/music-production-skills -g -s session-folders
```

# 任意の設定

保存先、優先するアプリ、独自の命名規則は、ユーザーの指示 File（`AGENTS.md` や `CLAUDE.md`）から読みます。ユーザーが希望したら、次のように書き足す。このリポジトリの `AGENTS.md` には書かない。

```markdown
- 音楽の制作 Folder は `~/Music/Sessions/<年>/` に作る。
- 全曲をまとめる Atmos の工程では、WaveLab を優先する。
```

# 使い方

ユーザーに使い方を聞かれたら、次の依頼の例を示します。

| 依頼の例 | 使う Skill |
|---|---|
| 「Artist の Album、5 曲、Atmos と Stereo で EP の Folder を作って」 | `session-folders` |
| 「この Mastering の Folder を整理して」 | `session-folders` |
| 「Stereo の Album を Mastering する手順を教えて」 | `session-folders` |
| 「この Folder 名を規則に合わせて」 | `file-naming` |
| 「受け取った Multitrack を種類別に分けて」 | `stem-sorting` |

- 対応する Project の形式と、参照する Audio を調べられるかどうかは、`.agents/skills/session-folders/references/hierarchy.md` の「Project 形式ごとの参照」に書かれています。
