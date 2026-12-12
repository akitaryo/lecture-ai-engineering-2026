# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：
"Plan: 36 to add, 0 to change, 0 to destroy."

- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```
 # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "ViUGuAuVGZr3M5rOjdYeXB0JTR2TFVdsZfFalmfvEOc="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID" = "us.amazon.nova-lite-v1:0"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }


```

- STEP 4 の apply の最後の行：website_bucket_name = "simplechat-web-882393c58709dc55c68575a005"
"Apply complete! Resources: 36 added, 0 changed, 0 destroyed."
- STEP 4 の `cloudfront_distribution_id`："E3NRHOBBH14H29"
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：HTTP/2 401 
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```
2026-12-12T03:52:49.688000+00:00 2026/12/12/[$LATEST]13afbc11a8d64a4da4cf26436757c06d Using model: us.amazon.nova-lite-v1:0
2026-12-12T03:52:50.627000+00:00 2026/12/12/[$LATEST]13afbc11a8d64a4da4cf26436757c06d Bedrock response: {"output": {"message": {"content": [{"text": "2023年1月1日現在、日本の総人口は約1億2490万人です。これは前年比で約40万人減少しています。高齢化が進む中、出生率の低下も人口減少の要因の一つとなっています。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 4, "outputTokens": 69, "totalTokens": 73, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-12T03:52:50.649000+00:00 2026/12/12/[$LATEST]13afbc11a8d64a4da4cf26436757c06d REPORT RequestId: e62b6b70-1a16-4560-a8aa-f054d736a1dc    Duration: 2787.95 ms    Billed Duration: 3138 ms        Memory Size: 128 MB     Max Memory Used: 90 MB  Init Duration: 349.08 ms
```

- 気づき・疑問：
S3、Cognito、Bedrock、Lambda など AWS 上の各サービスの役割を意識してコマンドを実行でき、プログラム全体を俯瞰しやすかったです。一方で、個々の AWS サービスの内部の仕組みはまだ分からないため、さらに詳しく知りたいです

## 宿題

<!-- 基礎・実装・発展1・発展2のどれか1つに取り組めば完了です。 -->

- 取り組んだレベル：
基礎・実装・発展1・発展2

- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：
動作：
時刻 : 2026-12-12 03:52:49 UTC
使ったモデル :`us.amazon.nova-lite-v1:0`
トークン数 : 入力 4・出力 69・合計 73 トークン、
実行時間 :  2,787.95 ms（課金対象 3,138 ms）

公開範囲：
画面の CloudFront URL はインターネットから開けるが、ログインできるのは `allowed_emails` に設定した利用者だけ。API の `/chat` は Cognito 認証で保護され、未ログイン者ははじかれる。画面からのサインアップは無効で、許可リスト外の利用者はサインアップもログインもできまない。

構成：
CloudFront（画面配信）＝`aws_cloudfront_distribution.website`、S3（画面ファイル）＝`aws_s3_bucket.website` と `aws_s3_object.*`、
Cognito（認証）＝`aws_cognito_user_pool.chatbot`・`aws_cognito_user_pool_client.chatbot`・`aws_cognito_user.allowed`、
API Gateway（API 入口・認証）＝`aws_api_gateway_*`、
Lambda（アプリ処理）＝`aws_lambda_function.chat`、
Bedrock（回答生成）＝`aws_iam_role_policy.chat_lambda_bedrock`、
CloudWatch Logs（ログ）＝`aws_cloudwatch_log_group.chat_lambda`。

月額試算 :  
・月 20,000 回（利用者 100 人 × 1 日 10 回 × 20 日）と仮定
・記録した1回分の usage（入力 4、出力 69 トークン）が毎回同じと仮定。
・入力 $0.06／100万トークン、出力 $0.24／100万トークンに従えば、`20,000 × (4 × $0.06 + 69 × $0.24) ÷ 1,000,000 = $0.336/月` 

-AI ツールを使った箇所と、自分で確かめた範囲： 
回答の整理に AI を利用。デプロイ結果、未ログイン時の API 応答、モデル・トークン数・実行時間は記録済みの出力に基づく、月額は明記した利用量と単価の仮定による試算。

気づき・疑問：
・基礎では、月額は質問数や会話履歴によって変わり、推論以外の AWS サービス料金も考慮する必要があると分かった。
・発展では、Blue/Green ではバージョンごとのモデル設定も結果に影響し、今回のように意図した変更以外の差があると比較が難しい。AI の報告だけで判断せず実状態を照合し、plan を確認して承認前に止めることが大切だと感じた。Gemini API の 429・503 やタイムアウトの具体的な発生条件は、今後さらに調べたい。

### 実装 の記録

<!-- 実装に取り組んだ場合だけ書きます。 -->

- 変更したところと理由：
`terraform.tfvars` の `model_id`
旧 : "us.amazon.nova-lite-v1:0"
新 : "us.amazon.nova-micro-v1:0"

- plan の差分（最後の行と、変わるリソース）：
Plan: 0 to add, 1 to change, 0 to destroy.
"aws_lambda_function" "chat" {
        id                             = "simplechat-chat"
      ~ last_modified                  = "2026-12-12T03:43:49.191+0000" -> (known after apply)
      ~ source_code_hash               = "ViUGuAuVGZr3M5rOjdYeXB0JTR2TFVdsZfFalmfvEOc=" -> "6sEj2p/CSyv/icBgJKEzFkNTy+OjEMgk/7Q0mjmGAmI="
        tags                           = {}

- 変更の前後の結果（同じ質問での違い）：

質問 : 日本の今の人口

回答とトークン数 (変更前) : 
2023年1月1日現在、日本の総人口は約1億2490万人です。これは前年比で約40万人減少しています。高齢化が進む中、出生率の低下も人口減少の要因の一つとなっています。(68 tokens)

回答とトークン数 (変更後) :
2023年10月時点での日本の総人口は約1億2,400万人です。しかし、人口は常に変化しており、出生率や死亡率、移民などによって変動しています。最新の統計を確認するには、政府のウェブサイトや統計局のデータを参照することをお勧めします。(78tokens)

- 戻し方（実際に戻した場合はその結果）：
git restore index.pyで変更前に戻した。
回答とトークン数 (変更を戻した後) :
2023年現在の日本の総人口は、約1億2,400万人です。これは2020年国勢調査に基づく推計値であり、実際の人口は毎年変動しています。日本の人口は長年減少傾向にあり、高齢化が進んでいることも特徴の一つです。(76tokens)

### 発展1 の記録

<!-- 発展1 に取り組んだ場合だけ書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：
外部の LLM API,Gemini APIに接続

- API の仕様（認証・リクエストとレスポンスの形）：
認証の形 : 
`Content-Type: application/json` と `x-goog-api-key` ヘッダーで認証
リクエストの形 : 
`contents` に `role`（`user` / `model`）と `parts: [{"text": "..."}]` を送る。生成設定は `generationConfig` の `maxOutputTokens: 512`、`temperature: 0.7`。
レスポンスの形 : 
会話履歴の `assistant` は送信時に `model` へ変換し、画面へ返す履歴では `assistant` のまま保持する。回答は `candidates[0].content.parts[0].text`、トークン数は `usageMetadata` から取得する。

- API キーの渡し方：
・キーの値はコードや Terraform state に含めず、AWS CLI で Secrets Manager の `simplechat/gemini-api-key` に保存。
・Terraform はシークレットの ARN のみを読み、Lambda の `GEMINI_API_KEY_SECRET_ARN` 環境変数に渡す。
・Lambda の実行ロールには、その ARN に限定した`secretsmanager:GetSecretValue` を付与し、`index.py` が取得したキーを実行環境内で再利用する。キー自体は記録しない。

- 観測した失敗と、その原因・修正の根拠：
キー取得に失敗して Lambda が 500 を返す事例を観測。シークレット未作成・ARN 未設定・読み取り権限不足が原因と考え修正。実行前にシークレットと IAM 権限を確認し、修正の正当性を確認した。

- 動作の結果（Lambda のログなど）：
2026-12-12T05:34:18.430000+00:00 2026/12/12/[$LATEST]e2c8cfb1a3954044b548d95e88d568b2 Using model: gemini-3.5-flash-lite
2026-12-12T05:34:19.757000+00:00 2026/12/12/[$LATEST]e2c8cfb1a3954044b548d95e88d568b2 REPORT RequestId: f2ab9459-d2aa-4c07-b289-f4f8c8b7aef6    Duration: 3388.74 ms    Billed Duration: 3662 ms        Memory Size: 128 MB     Max Memory Used: 92 MB  Init Duration: 273.19 ms

### 発展2 の記録

<!-- 発展2 に取り組んだ場合だけ書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：
エラーが 0 件、応答時間が Blue の 2 倍を超えない、回答が質問に沿っている。3 件未満なら呼び出しを追加する
- 2-1 Green の変更：
model_id  = "gemini-3.5-flash-lite" -> "gemini-3.8-flash"
Version2は10%
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：

      + routing_config {
          + additional_version_weights = (known after apply)

      ~ version                        = "1" -> (known after apply)
      ~ "MODEL_ID"                  = "gemini-3.5-flash-lite" -> "gemini-3.8-flash"
     

- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
Verion 1 : 27 (Using model: gemini-3.5-flash-lite :  Duration: 約400 ms     Billed Duration: 約400 ms)
Verion 2 : 3 (Using model: gemini-3.8-flash, Duration: 約27000 ms   Billed Duration: 約27000 ms)


- 2-1 切り替えたか、切り戻したか、その理由：
切り戻した。gemini-3.8-flashの応答時間が非常に長く、非効率なため
- 2-1 切り戻しにかかった時間：
00:12:48
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
Terraform will perform the following actions:

  # aws_lambda_alias.live will be updated in-place
  ~ resource "aws_lambda_alias" "live" {
      ~ function_version = "2" -> "1"
        id               = "arn:aws:lambda:us-east-1:709012327605:function:simplechat-chat:live"
        name             = "live"
        # (5 unchanged attributes hidden)
    }

- 2-2 使った AI と、指示（貼り付け）：
Copilot

"""
simplechat の Lambda を、エイリアス live の重み付けで Blue/Green に切り替える作業を手伝ってください。
作業するディレクトリは simplechat/terraform です。手順は lectures/07/problem.md の「2-1」と同じです。

Green の変更：<例：index.py の maxTokens を 16 にする（わざと小さくして、回答が途中で切れる Green にする）>
判断の基準：<例：エラーが 0 件、応答時間が Blue の 2 倍を超えない、回答が途中で切れない（ログの stopReason が max_tokens でない）>

次のルールを必ず守ってください。
- 次の 3 か所では作業を止めて報告し、私が「承認」と書くまで先に進まない
  1. Green を出す terraform apply の前（plan の結果を報告する）
  2. カナリアの確認のあと（バージョンごとの回数・エラー・応答時間を表にし、切り替えか切り戻しかを、理由とともに提案する）
  3. 切り替え（または切り戻し）の terraform apply の前
- terraform apply には、私が承認した plan のファイルだけを渡す。-auto-approve は使わない
- terraform destroy、terraform state のコマンド、force-unlock、AWS の設定の変更はしない
- 変更してよいファイルは terraform.tfvars と、Green の変更に必要なファイルだけ
- アカウント ID・メールアドレス・トークンを報告に書かない
- 分からないこと、想定と違うことがあれば、推測で進めずに止めて質問する
"""

- 2-2 ① デプロイの報告と、自分の判断：
下記を承認した。
対象	plan の内容
aws_lambda_function.chat	in-place 更新。index.py の maxOutputTokens=16 を反映し、新しいバージョンを発行
aws_lambda_alias.live	in-place 更新。現在の Blue バージョン 2 を維持し、新 Green へ 10% を振り分け
合計	0 to add, 2 to change, 0 to destroy

- 2-2 ② カナリアの状況の報告と、自分の判断：
差分・エラー要因を確認してから決めることに。
カナリア結果の報告です。 30回の呼び出しで、Blue v2 は27回、Green v4 は3回でした。Duration 平均・最大は、2-1 の手順に従いコールドスタートを除き、成功した呼び出しで集計しています。

Version	実行回数	エラー	エラー内訳	成功時の warm Duration（平均 / 最大）	Gemini の finishReason
Blue v2	27	12	HTTP 429: 5、HTTP 503: 1、timeout: 6	16,517 ms / 24,933 ms	STOP: 15
Green v4	3	0	なし	436 ms / 516 ms	STOP: 3
Green は per-version のエラー0件・応答時間基準を満たし、短い Hello のテストでは出力切れもありませんでした。ただし、意図した Green 変更は maxOutputTokens=16 だけなのに、ログでは Blue が gemini-3.8-flash、Green が gemini-3.5-flash-lite でした。モデルも異なるため性能差を token 上限変更だけの効果とは判断できません。また、Blue のエラー12件があるため、全体でエラー0件という基準は未達です。短い Hello では16トークン制限が効く長さの回答を検証できていません。


※追加のエラー確認結果
下記を踏まえ、切り戻しを選択
追加調査結果です。設定値は Blue v2=gemini-3.8-flash、中間の v3 と Green v4=gemini-3.5-flash-lite でした。v2 は以前のモデル設定が固定された公開バージョンで、Green v4 は現在の設定から発行されたため、Blue/Green の比較にはモデル差も含まれています。

Blue v2 の12件の失敗は HTTP 429 が5件（平均86 ms）、HTTP 503 が1件（2,737 ms）、timeout が6件（平均25,055 ms、Lambda コードの HTTP timeout は25秒）でした。ログは HTTP ステータスしか記録しておらず、Google API のエラー本文は残っていないため、429の具体的な quota 制限までは特定できません。Green v4 は3回すべて成功し finishReason=STOP でしたが、Hello の応答では16トークン上限が発動していません。エラー0件・短い質問への応答という結果はありますが、単一変更の比較や長い回答の切り詰め確認としては不十分です。全30回ではエラー12件のため、全体のエラー0件基準も満たしていません。

- 2-2 ③ 切り替えの報告と、自分の判断：
下記を承認
切り戻し plan を作成・確認しました。まだ apply していません。

Plan: 0 to add, 1 to change, 0 to destroy
変更対象: aws_lambda_alias.live のみ
主バージョン: 2 → 2（Blue v2 を維持）
追加重み: Green v4 の 10% → なし（Green を0%にする）
保存済み plan: simplechat/terraform/day7-rollback.tfplan

- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：
ASWのSSO認証が切れている状況で無理やりログインを試みる場面があった。またこちらの意図になく、モデルの変更を試みていた。(それに気付かなかった)


## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済 / 後で行う（予定の時期：　　）
済
- `terraform destroy` の最後の行：Destroy complete! Resources: 37 destroyed.
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：
バケット simplechat-tfstate-xxxxxxxx-us-east-1 を削除しました。
