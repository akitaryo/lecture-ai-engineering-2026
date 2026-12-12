# lambda/index.py
import json
import os
import re
import urllib.request
import boto3


# Lambda コンテキストからリージョンを抽出する関数
def extract_region_from_arn(arn):
    # ARN 形式: arn:aws:lambda:region:account-id:function:function-name
    match = re.search('arn:aws:lambda:([^:]+):', arn)
    if match:
        return match.group(1)
    return "us-east-1"  # デフォルト値

# Secrets Manager のクライアントと API キーを実行環境内で再利用する
secrets_manager_client = None
GEMINI_API_KEY = None
GEMINI_API_KEY_SECRET_ARN = os.environ.get("GEMINI_API_KEY_SECRET_ARN")

# モデルID
MODEL_ID = os.environ.get("MODEL_ID", "gemini-3.5-flash-lite")

# 1 回のリクエストで受け付ける量の上限
MAX_MESSAGE_CHARS = 4000     # 1 つのメッセージの文字数
MAX_HISTORY_MESSAGES = 20    # モデルに送る会話の履歴の数（古いものから捨てる）

# 画面に返す HTTP ヘッダー（CORS）
RESPONSE_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token",
    "Access-Control-Allow-Methods": "OPTIONS,POST"
}


# リクエストの内容に誤りがあるときに使う例外（400 を返す）
class BadRequest(Exception):
    pass


def make_response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": RESPONSE_HEADERS,
        "body": json.dumps(body)
    }


# リクエストボディを確かめ、メッセージと会話履歴を取り出す
def parse_request(event):
    try:
        body = json.loads(event.get('body') or '')
    except json.JSONDecodeError:
        raise BadRequest("request body must be JSON")
    if not isinstance(body, dict):
        raise BadRequest("request body must be a JSON object")

    message = body.get('message')
    if not isinstance(message, str) or not message.strip():
        raise BadRequest("message must be a non-empty string")
    if len(message) > MAX_MESSAGE_CHARS:
        raise BadRequest(f"message must be at most {MAX_MESSAGE_CHARS} characters")

    conversation_history = body.get('conversationHistory', [])
    if not isinstance(conversation_history, list):
        raise BadRequest("conversationHistory must be a list")
    for msg in conversation_history:
        if (not isinstance(msg, dict)
                or msg.get("role") not in ("user", "assistant")
                or not isinstance(msg.get("content"), str)
                or len(msg["content"]) > MAX_MESSAGE_CHARS):
            raise BadRequest("conversationHistory has an invalid message")

    # 新しいほうから MAX_HISTORY_MESSAGES 件だけ使う。
    # 会話はユーザーの発言から始める必要があるので、先頭の assistant は捨てる
    history = conversation_history[-MAX_HISTORY_MESSAGES:]
    while history and history[0]["role"] != "user":
        history = history[1:]

    return message, history


def lambda_handler(event, context):
    try:
        # コンテキストから実行リージョンを取得し、クライアントを初期化
        global secrets_manager_client, GEMINI_API_KEY
        if secrets_manager_client is None:
            region = extract_region_from_arn(context.invoked_function_arn)
            secrets_manager_client = boto3.client("secretsmanager", region_name=region)
            print(f"Initialized Secrets Manager client in region: {region}")

        if GEMINI_API_KEY is None:
            if not GEMINI_API_KEY_SECRET_ARN:
                raise RuntimeError("GEMINI_API_KEY_SECRET_ARN is not configured")
            secret = secrets_manager_client.get_secret_value(
                SecretId=GEMINI_API_KEY_SECRET_ARN
            )
            GEMINI_API_KEY = secret.get("SecretString")
            if not GEMINI_API_KEY:
                raise RuntimeError("Gemini API key secret has no SecretString")

        # event には、ログインのトークン（Authorization ヘッダー）やメールアドレスが
        # 含まれるため、ログにはそのまま書かない

        # リクエストボディの解析
        message, conversation_history = parse_request(event)

        print("Using model:", MODEL_ID)

        # 画面との会話履歴は assistant のまま保持し、Gemini 送信時だけ model に変換
        messages = conversation_history.copy()
        messages.append({
            "role": "user",
            "content": message
        })

        gemini_contents = []
        for msg in messages:
            gemini_contents.append({
                "role": "user" if msg["role"] == "user" else "model",
                "parts": [{"text": msg["content"]}]
            })

        request_payload = {
            "contents": gemini_contents,
            "generationConfig": {
                "maxOutputTokens": 16,
                "temperature": 0.7
            }
        }

        request = urllib.request.Request(
            f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_ID}:generateContent",
            data=json.dumps(request_payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": GEMINI_API_KEY
            },
            method="POST"
        )
        print("Calling Gemini generateContent API")
        with urllib.request.urlopen(request, timeout=25) as response:
            response_body = json.loads(response.read().decode("utf-8"))
        print("Gemini response:", json.dumps(response_body, ensure_ascii=False))

        candidates = response_body.get("candidates")
        if not candidates or not candidates[0].get("content", {}).get("parts"):
            raise Exception("No response content from the model")

        assistant_response = candidates[0]["content"]["parts"][0].get("text")
        if not isinstance(assistant_response, str):
            raise Exception("Model response does not contain text")

        # アシスタントの応答を会話履歴に追加
        messages.append({
            "role": "assistant",
            "content": assistant_response
        })

        # 成功レスポンスの返却
        return make_response(200, {
            "success": True,
            "response": assistant_response,
            "conversationHistory": messages
        })

    except BadRequest as error:
        print("Bad request:", str(error))
        return make_response(400, {
            "success": False,
            "error": str(error)
        })

    except Exception as error:
        # 詳しい内容はログにだけ書く（ロールの ARN などを画面に返さない）
        print("Error:", str(error))
        return make_response(500, {
            "success": False,
            "error": "Internal server error"
        })
