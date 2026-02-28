"""
コタロー X 自動投稿スクリプト
金・銀・コモディティ特化の定時投稿

GitHub Actions から実行される

TradingView テクニカル指標対応版
"""
import os
import tweepy
import random
from datetime import date, datetime
from typing import Optional, Dict, Any

# TradingView テクニカル分析
try:
    from tradingview_ta import TA_Handler, Interval
    TRADINGVIEW_AVAILABLE = True
except ImportError:
    TRADINGVIEW_AVAILABLE = False

# 環境変数からAPIキーを取得
API_KEY = os.environ.get("X_API_KEY")
API_SECRET = os.environ.get("X_API_SECRET")
ACCESS_TOKEN = os.environ.get("X_ACCESS_TOKEN")
ACCESS_TOKEN_SECRET = os.environ.get("X_ACCESS_TOKEN_SECRET")

# 投稿テンプレート（20パターン）
MORNING_TEMPLATES = [
    # 朝の価格速報用
    """おはようございます。コタローです。

本日の貴金属価格をチェック。
金は中央銀行の買い支えが続く限り、長期では上昇トレンド。

紙幣を信じるな、歴史を信じろ。

#金 #銀 #コモディティ #投資""",

    """おはようございます。

「金はバブルではない。バブルは紙幣だ」
— ジム・リカーズ

今日も冷静にマーケットを見ていきましょう。

#ゴールド #シルバー #資産防衛""",

    """おはようございます。コタローです。

実質金利がマイナスの間、金は輝き続ける。
FRBの政策を注視しながら、長期目線で。

#金投資 #インフレヘッジ #資産運用""",
]

NOON_TEMPLATES = [
    # 昼のニュース解説用
    """【中央銀行の金購入が止まらない理由】

ドル離れのヘッジ。
各国はドル一極集中のリスクを認識している。

中央銀行が買っているものを、
個人投資家も検討すべき。

#金 #ドル #中央銀行""",

    """【ゴールド/シルバー比とは？】

金価格 ÷ 銀価格 = GSR

過去平均は約60。
これを大きく上回れば銀は割安、
下回れば銀は割高。

シンプルだが有効な指標。

#銀投資 #コモディティ""",

    """【なぜ金を持つのか】

1. インフレヘッジ
2. 通貨リスクヘッジ
3. 地政学リスクヘッジ
4. ポートフォリオの分散

保険として、資産の10%程度が目安。

#金投資 #資産防衛""",
]

EVENING_TEMPLATES = [
    # 夕方の振り返り用
    """本日のマーケット振り返り。

金価格はドル指数との逆相関が続く。
ただし、地政学リスクが高まると
両方上昇するパターンも。

相関が崩れた時こそ注目。

#金 #ドル #マーケット分析""",

    """Claudeで投資分析を効率化する方法。

・決算書の要点抽出
・センチメント分析
・シナリオ分析

明日、具体的なプロンプトを紹介します。

#Claude #AI投資 #プロンプト""",

    """「ポートフォリオの10%は金を持て。保険料だと思え」
— ジム・リカーズ

上がっても下がっても、持ち続ける。
それが保険としての金の役割。

#金投資 #ポートフォリオ""",
]

PROMPT_TEMPLATES = [
    # 神プロンプト紹介用
    """【Claude神プロンプト】金価格分析

「現在の地政学リスクが金価格に
織り込んでいるプレミアムを
算出してください」

このプロンプトでリスクを定量化。
詳しくはプロフィールから。

#Claude #金分析 #AIプロンプト""",

    """【Claude神プロンプト】銀の需給分析

「銀の産業需要（太陽光・EV・5G）と
供給制約を分析し、
2030年までの価格予測を」

AI×投資で効率化。

#Claude #銀投資 #プロンプト""",

    """【Claude神プロンプト】危機シナリオ

「ドル基軸通貨の地位喪失が
起きた場合の金・銀価格を
リカーズ視点で分析」

最悪を想定し、備える。

#Claude #金 #リスク管理""",
]

EDUCATIONAL_TEMPLATES = [
    """【金投資の基礎】

物理金（現物）vs ペーパーゴールド（ETF）

・現物: 保管コストあり、カウンターパーティリスクなし
・ETF: 流動性高い、信用リスクあり

目的で使い分けを。

#金投資 #ETF #現物""",

    """【銀が「働く金属」と呼ばれる理由】

需要の50%以上が産業用途。
・太陽光パネル
・電気自動車
・5G通信機器

金とは違う値動きをする理由。

#銀投資 #コモディティ""",

    """【実質金利と金価格の関係】

実質金利 = 名目金利 - インフレ率

これがマイナス → 金上昇
これがプラス → 金下落

シンプルだが最も重要な指標。

#金投資 #実質金利""",
]

CONTRARIAN_TEMPLATES = [
    """【金投資のベアケース】

・実質金利の上昇
・ドル高の長期化
・デフレシナリオ
・暗号資産への代替

ブルケースだけでなく、
リスクも常に把握しておく。

#金投資 #リスク管理""",

    """【銀投資の注意点】

・金より値動きが激しい
・産業需要に左右される
・リセッションで下落しやすい

「貧者の金」ではなく、
特性を理解して保有する。

#銀投資 #ボラティリティ""",
]

ALL_TEMPLATES = (
    MORNING_TEMPLATES +
    NOON_TEMPLATES +
    EVENING_TEMPLATES +
    PROMPT_TEMPLATES +
    EDUCATIONAL_TEMPLATES +
    CONTRARIAN_TEMPLATES
)


# ===== TradingView テクニカル指標 =====

def fetch_technicals() -> Optional[Dict[str, Any]]:
    """TradingViewからテクニカル指標を取得"""
    if not TRADINGVIEW_AVAILABLE:
        return None

    try:
        # Gold ETF (GLD)
        gold = TA_Handler(
            symbol="GLD",
            exchange="AMEX",
            screener="america",
            interval=Interval.INTERVAL_1_DAY
        )
        gold_data = gold.get_analysis()

        # Silver ETF (SLV)
        silver = TA_Handler(
            symbol="SLV",
            exchange="AMEX",
            screener="america",
            interval=Interval.INTERVAL_1_DAY
        )
        silver_data = silver.get_analysis()

        gold_price = gold_data.indicators.get("close", 0)
        silver_price = silver_data.indicators.get("close", 0)
        gsr = gold_price / silver_price if silver_price > 0 else 0

        return {
            "gold": {
                "price": gold_price,
                "change": gold_data.indicators.get("change", 0),
                "rsi": gold_data.indicators.get("RSI", 0),
                "macd": gold_data.indicators.get("MACD.macd", 0),
                "macd_signal": gold_data.indicators.get("MACD.signal", 0),
                "recommendation": gold_data.summary.get("RECOMMENDATION", "NEUTRAL"),
            },
            "silver": {
                "price": silver_price,
                "change": silver_data.indicators.get("change", 0),
                "rsi": silver_data.indicators.get("RSI", 0),
                "recommendation": silver_data.summary.get("RECOMMENDATION", "NEUTRAL"),
            },
            "gsr": round(gsr, 2),
        }
    except Exception as e:
        print(f"TradingView fetch error: {e}")
        return None


def interpret_rsi(rsi: float) -> str:
    """RSI値の解釈"""
    if rsi > 70:
        return "過熱圏⚠️"
    elif rsi > 60:
        return "やや強気"
    elif rsi < 30:
        return "売られすぎ"
    elif rsi < 40:
        return "やや弱気"
    else:
        return "中立"


def interpret_gsr(gsr: float) -> str:
    """GSR（金銀比）の解釈"""
    if gsr > 80:
        return "銀は歴史的割安水準"
    elif gsr > 70:
        return "銀は相対的に割安"
    elif gsr < 50:
        return "銀は相対的に割高"
    else:
        return "適正水準"


def format_recommendation(rec: str) -> str:
    """推奨シグナルの日本語化"""
    mapping = {
        "STRONG_BUY": "強い買い📈",
        "BUY": "買い📈",
        "NEUTRAL": "中立",
        "SELL": "売り📉",
        "STRONG_SELL": "強い売り📉",
    }
    return mapping.get(rec, rec)


def generate_market_comment(gold: dict, silver: dict, gsr: float) -> str:
    """テクニカル状況から市場コメントを自動生成"""
    comments = []

    # RSI based comments
    rsi = gold.get("rsi", 50)
    if rsi > 70:
        comments.append("金は過熱感あり、調整に注意")
    elif rsi > 60:
        comments.append("金は強い上昇トレンド継続中")
    elif rsi < 30:
        comments.append("金は売られすぎ、反発の可能性")
    elif rsi < 40:
        comments.append("金は弱含み、押し目を待つ局面")

    # MACD based comments
    macd = gold.get("macd", 0)
    macd_signal = gold.get("macd_signal", 0)
    if macd > macd_signal and macd > 0:
        comments.append("MACDは強気シグナル点灯中")
    elif macd < macd_signal and macd < 0:
        comments.append("MACDは弱気シグナル継続")

    # GSR based comments
    if gsr > 80:
        comments.append("銀は歴史的割安、長期保有の好機か")
    elif gsr > 70:
        comments.append("銀は相対的に割安水準")
    elif gsr < 50:
        comments.append("銀は金に対して割高")

    # Recommendation based
    rec = gold.get("recommendation", "NEUTRAL")
    if rec == "STRONG_BUY":
        comments.append("複合指標は強い買いを示唆")
    elif rec == "STRONG_SELL":
        comments.append("複合指標は売り圧力を示唆")

    # Select the most relevant comment (priority: RSI > GSR > MACD > Rec)
    if comments:
        return comments[0]
    return "中央銀行の買い支えが続く限り、長期では上昇トレンド"


def generate_technical_post() -> Optional[str]:
    """テクニカル指標付き投稿を生成"""
    data = fetch_technicals()
    if not data:
        return None

    gold = data["gold"]
    silver = data["silver"]
    gsr = data["gsr"]

    # 市場コメントを自動生成
    comment = generate_market_comment(gold, silver, gsr)

    # 朝の投稿テンプレート（テクニカル付き）
    templates = [
        f"""おはようございます。コタローです。
{comment}

📊 本日のテクニカル

金(GLD): ${gold['price']:.2f} ({gold['change']:+.1f}%)
RSI: {gold['rsi']:.0f} {interpret_rsi(gold['rsi'])}
シグナル: {format_recommendation(gold['recommendation'])}

銀(SLV): ${silver['price']:.2f}
GSR: {gsr} {interpret_gsr(gsr)}

#金 #銀 #テクニカル分析""",

        f"""【本日のゴールド・シルバー】
{comment}

金ETF(GLD): ${gold['price']:.2f}
RSI(14): {gold['rsi']:.0f} → {interpret_rsi(gold['rsi'])}
判定: {format_recommendation(gold['recommendation'])}

GSR: {gsr}
{interpret_gsr(gsr)}

#金投資 #銀投資 #コモディティ""",

        f"""📈 テクニカルチェック
{comment}

GLD: ${gold['price']:.2f} (RSI {gold['rsi']:.0f})
SLV: ${silver['price']:.2f} (RSI {silver['rsi']:.0f})

MACD: {'強気' if gold['macd'] > gold['macd_signal'] else '弱気'}クロス
GSR: {gsr}

#ゴールド #シルバー #投資""",
    ]

    # 日付ベースでテンプレートを選択
    today = date.today()
    seed = today.year * 10000 + today.month * 100 + today.day
    random.seed(seed)

    return random.choice(templates)


def get_time_based_template():
    """時間帯に応じたテンプレートを選択"""
    now = datetime.now()
    hour = now.hour

    # 日付をシードにして同じ日は同じ投稿に
    today = date.today()
    seed = today.year * 10000 + today.month * 100 + today.day + hour

    random.seed(seed)

    if 6 <= hour < 10:
        templates = MORNING_TEMPLATES
    elif 11 <= hour < 14:
        templates = NOON_TEMPLATES
    elif 18 <= hour < 22:
        templates = EVENING_TEMPLATES
    else:
        # その他の時間帯
        templates = EDUCATIONAL_TEMPLATES + PROMPT_TEMPLATES

    return random.choice(templates)


def get_daily_post():
    """日付をシードにしてその日の投稿を決定（レガシー互換）"""
    today = date.today()
    seed = today.year * 10000 + today.month * 100 + today.day
    random.seed(seed)
    return random.choice(ALL_TEMPLATES)


def add_disclaimer(text):
    """免責表記を追加"""
    disclaimer = "\n\n※投資助言ではありません。投資判断はご自身の責任で。"
    if len(text) + len(disclaimer) <= 280:
        return text + disclaimer
    return text


def post_to_x(use_technicals: bool = True):
    """Xに投稿

    Args:
        use_technicals: テクニカル指標付き投稿を優先するか
    """
    if not all([API_KEY, API_SECRET, ACCESS_TOKEN, ACCESS_TOKEN_SECRET]):
        print("ERROR: API keys not configured")
        return False

    client = tweepy.Client(
        consumer_key=API_KEY,
        consumer_secret=API_SECRET,
        access_token=ACCESS_TOKEN,
        access_token_secret=ACCESS_TOKEN_SECRET
    )

    # テクニカル指標付き投稿を試行（朝のみ）
    text = None
    now = datetime.now()
    if use_technicals and 6 <= now.hour < 10:
        text = generate_technical_post()
        if text:
            print("Using technical analysis post")

    # フォールバック: 通常テンプレート
    if not text:
        text = get_time_based_template()
        print("Using standard template")

    # text = add_disclaimer(text)  # 文字数オーバーの場合はコメントアウト

    try:
        response = client.create_tweet(text=text)

        if response.data:
            tweet_id = response.data["id"]
            print(f"SUCCESS: Tweet posted")
            print(f"Tweet ID: {tweet_id}")
            print(f"Text: {text[:80]}...")
            return True
        else:
            print(f"ERROR: {response}")
            return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False


if __name__ == "__main__":
    post_to_x()
