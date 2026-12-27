# 名前と中身の確認

名前から分けた種類と、実際の音が大きく食い違っていないかを調べる手がかりです。音の特徴だけで楽器は決められないので、怪しい File を挙げ、聴いて確かめてもらいます。結果だけを見て改名しません。

## 見るもの

| 項目 | 分かること |
|---|---|
| 長さ、Sample Rate、Channel 数 | ほかの File と違えば、書き出しの設定が揃っていない |
| Peak と RMS | 極端に小さければ、無音の File |
| 帯域ごとのエネルギー | 下の表の帯域が弱ければ、名前と中身が違うおそれがある |

| 種類 | 主な帯域 |
|---|---|
| Bass、Kick | 20〜250Hz |
| Vocal | 250〜4000Hz |
| HiHat、Overheads | 4000Hz 以上 |

## 調べ方

`ffmpeg` が入っていれば、形式や Bit Depth を気にせずに読めます。入っていなければ、インストールするかを先にユーザーに聞きます。

```bash
ffmpeg -hide_banner -nostats -i "VO Lead 1.wav" -af volumedetect -f null - 2>&1 | grep -E 'Stream|Duration|mean_volume|max_volume'
```

帯域ごとに比べるときは、`-af` の前に Filter を足します。低域なら `lowpass=f=250,volumedetect`、高域なら `highpass=f=4000,volumedetect` です。`mean_volume` を比べ、同じ種類のほかの File と傾向が違うものを探します。

音の少ない区間が長い File や、強い Effect のかかった File は、上の表の傾向から外れることがあります。
