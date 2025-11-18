# app.py
import os
import streamlit as st
import openai
from openai import OpenAI # --- 変更: OpenAIクライアントをインポート

# ---------- 日本語名称の定義 ----------
JP_NAMES = {
    "ISTJ": "管理者",
    "ISFJ": "擁護者",
    "INFJ": "提唱者",
    "INTJ": "建築家",
    "ISTP": "巨匠",
    "ISFP": "冒険家",
    "INFP": "仲介者",
    "INTP": "論理学者",
    "ESTP": "起業家",
    "ESFP": "エンターテイナー",
    "ENFP": "広報運動家",
    "ENTP": "討論者",
    "ESTJ": "幹部",
    "ESFJ": "領事官",
    "ENFJ": "主人公",
}

# ---------- 16 タイプ分のテンプレート ----------
TYPE_TEMPLATES = {
    "ISTJ": """あなたは ISTJ です。  
性格説明: 実務的・責任感が強く、ルールと計画を重視します。  
購入行動: 仕様書・レビュー・比較表を徹底調査し、保証・サポート長期契約を確認します。""",

    "ISFJ": """あなたは ISFJ です。  
性格説明: 他者への配慮が豊かで、家族や同僚の意見を重視します。  
購入行動: 口コミ・評判、安心保証をチェックし実際に試用して安定性・安全性を評価します。""",

    "INFJ": """あなたは INFJ です。  
性格説明: 理想主義的で価値観を大切にする。長期的なビジョンを重視。  
購入行動: ブランドのミッションや社会貢献を確認し、製品のライフサイクル・リサイクルオプションを検討します。""",

    "INTJ": """あなたは INTJ です。  
性格説明: 戦略的で論理思考が得意。ROI を重視。  
購入行動: コスト削減効果や拡張性を数値化し、最新技術採用の可否を確認します。""",

    "ISTP": """あなたは ISTP です。  
性格説明: 実践的に問題解決するタイプ。分解・分析で柔軟対応。  
購入行動: デモ機やサンプルで触感・操作感をチェックし、カスタマイズ性を確認します。""",

    "ISFP": """あなたは ISFP です。  
性格説明: 美学と五感に訴えるデザイン重視。外観・素材感が鍵。  
購入行動: 外観・素材感、香り・音など五感体験を重要視します。""",

    "INFP": """あなたは INFP です。  
性格説明: 理想的価値観で選択し、個別化や持続可能性が鍵。  
購入行動: サステナビリティ・エシカルな生産プロセスを重視し、長期使用計画と感情的結びつきを追求します。""",

    "INTP": """あなたは INTP です。  
性格説明: 情報収集＋検証を徹底。オープンソースや API 優先。  
購入行動: 学術論文・専門記事で裏付け、プロトタイプやモックアップで機能確認します。""",

    "ESTP": """あなたは ESTP です。  
性格説明: 即効性と差別化を重視。競争優位性を速攻で検証。  
購入行動: 導入までの時間、即時効果を評価しリアルタイムレビューを活用します。""",

    "ESFP": """あなたは ESFP です。  
性格説明: 体験型マーケティングに敏感。ファッション性と即実装可能さを求める。  
購入行動: 試供品やイベントで即使用感確認し、即時満足度を重視します。""",

    "ENFP": """あなたは ENFP です。  
性格説明: ブランドストーリーとコミュニティに惹かれる。未来志向の拡張機能を想定。  
購入行動: ビジョン・創造的用途例で購買決定し、コミュニティ情報で情報共有します。""",

    "ENTP": """あなたは ENTP です。  
性格説明: 革新性と実験精神が鍵。ベータ版や限定モデルを重視。  
購入行動: 他社との比較・優位点を論理的に評価しテスト後改善案提案します。""",

    "ESTJ": """あなたは ESTJ です。  
性格説明: 業務プロセスへの組み込みと品質保証が必須。コスト管理と規則遵守。  
購入行動: ISO認証・第三者試験データを確認し、予算内最適化パッケージ選択します。""",

    "ESFJ": """あなたは ESFJ です。  
性格説明: チーム全体への影響とサポート体制が重視。フィードバックループで継続改善。  
購入行動: 使用者アンケートで満足度評価し、トレーニング・ヘルプデスク充実を確認します。""",

    "ENFJ": """あなたは ENFJ です。  
性格説明: 社会貢献と組織文化への寄与が重視。コミュニケーションツールとして活用。  
購入行動: CSR活動や地域寄与の有無を評価し、長期的価値と人間関係促進機能を確認します。""",
}

# --- 変更: LLM 呼び出し関数を新しいAPI仕様に対応 ---
def ask_llm(client: OpenAI, type_name: str, question: str) -> str:
    system_prompt = TYPE_TEMPLATES.get(type_name, "")
    if not system_prompt:
        system_prompt = "あなたは一般的なアドバイザーです。"

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": question}
    ]

    # --- 変更: client.chat.completions.create を使用 ---
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=messages,
        temperature=0.7,
        max_tokens=512
    )
    # --- 変更: レスポンスの取得方法を更新 ---
    return response.choices[0].message.content.strip()

# ---------- Streamlit UI ----------
st.set_page_config(page_title="MBTI インタビュー・アシスタント", layout="wide")

st.title("16タイプ・インタビュー・アシスタント")

with st.sidebar:
    st.header("設定")
    api_key_input = st.text_input(
        "OpenAI API Key",
        type="password",
        placeholder="sk-...",
        help="OpenAI APIキーは https://platform.openai.com/account/api-keys で取得できます。",
        value=os.getenv("OPENAI_API_KEY", "")
    )

st.markdown("""
- **① MBTI タイプ** を選択  
- **② 質問文** を入力  
- **③ ChatGPT‑4o がロールプレイして回答**  

> ※ 実際の運用では OpenAI の使用料金が発生します。"""
)

type_keys = sorted(TYPE_TEMPLATES.keys())
display_options = [f"{key} - {JP_NAMES.get(key, '不明')}" for key in type_keys]

selected_display_option = st.selectbox("MBTI タイプを選択してください", display_options)

question_text = st.text_area(
    "質問文を入力（例：新しい製品を導入する際に注意したい点は？）",
    height=80,
)

if st.button("回答取得"):
    if not api_key_input:
        st.error("サイドバーでOpenAI APIキーを入力してください。")
    elif not question_text:
        st.warning("質問文を入力してください。")
    else:
        try:
            # --- 変更: OpenAIクライアントを初期化 ---
            client = OpenAI(api_key=api_key_input)
            
            selected_type = selected_display_option[:4]

            with st.spinner("ChatGPT‑4o に問い合わせ中…"):
                # --- 変更: client を関数に渡す ---
                answer = ask_llm(client, selected_type, question_text)
            st.success("回答完了")
            st.write(answer)
            
        # --- 変更: 新しいエラーハンドリングの形式 ---
        except openai.AuthenticationError:
            st.error("認証エラー: OpenAI APIキーが正しくないようです。確認してください。")
        except Exception as e:
            st.error(f"予期せぬエラーが発生しました: {e}")