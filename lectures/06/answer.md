# 第6回 解答

## 演習

<!-- [tool call] の行は、表示された行をそのまま貼り付けてください。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 1 のツールの名前：glossary_search_glossary
- STEP 2 の [tool call]：glossary_search_glossary({'query': '3レベル'})
- STEP 3 の [tool call]：fetch_fetch({'url': 'https://modelcontextprotocol.io/'})
- STEP 4 の [tool call]：
・aws_aws___search_documentation({'topics': ['general'], 'search_phrase': 'Amazon S3 バージョニング 概要'})
・aws_aws___search_documentation({'topics': ['general'], 'search_phrase': 'Using versioning in S3 buckets overview'})

- 気づき・疑問：
・第3回の演習では、このコード上のエージェントがtool callを直接行っていたが、今回はMCP サーバーが関数を呼び、結果をエージェントに返していた。実際、今回の「モデル応答」は 2 回で、tool callとtool returnの2段階になっている。
・aws を設定したSTEP4では、起動したコマンドはなく、サーバーはAWS が動かしエージェントが URL に接続することで、入力した質問の内容をAWS に送っていた。



## 宿題

<!-- 基礎・実装・発展のどれか1つに取り組めば完了です。 -->

- 取り組んだレベル：基礎 / 実装 / 発展
基礎・実装・発展すべて

- やったこと：
【基礎】
演習で使った用語集の MCP サーバーに、ツールをもう 1 つ公開した（get_lecture_summary）。
書き換えたのはサーバー側の app/mcp_server.py のみで、エージェント側を変えなくても、一覧にツールが増え、質問で呼ばれることを確かめた。
【実装】
第3回で作った make_quiz を、app/mcp_server.py で公開した。
なお、引数が範囲外のときに、分かりやすいメッセージを返すよう、下記のようなコーディングを施した。
if not terms:
        return f"第{lecture}回の用語は用語集にありません。"
そのうえで、外になる質問をして、そのメッセージがモデルにどう伝わるかを --trace で確認した。
【発展】
VS CodeにおけるMCPサーバーの設定方法を公式ドキュメントで調べ、演習で使ったapp/mcp_servers.json と比べた。


- 結果：
【基礎】
・エージェント側を変えずに、一覧に glossary_get_lecture_summary が増えたことを確認できた。
[glossary_get_lecture_summary]
指定した回（1始まりの整数）の講義の要点を返す。
・「第2回では何を学びますか？」と質問し、書き足したツールが呼ばれることを確認できた
--- trace ---
[tool call]   glossary_get_lecture_summary({'lecture': 2})
[tool return] glossary_get_lecture_summary -> # 第2回 ファインチューニングとLoRA
・uv run pytest -q を実行し、テストがすべて通ることを確認できた。
.....................                                                                                                                                                    [100%]
21 passed in 5.61s
【実装】
--- trace ---
[tool call]   glossary_make_quiz({'lecture': 99})
[tool return] glossary_make_quiz -> 第99回の用語は用語集にありません。…

【発展】
•調べた日付 :
2026/11/29
•参考した公式ドキュメントのURL :
https://code.visualstudio.com/docs/agent-customization/mcp-servers
•設定を書く場所：
ワークスペース内に.vscode/mcp.jsonを作成
•コマンドで起動する書き方：
ドキュメントで例として挙がっている"the Playwright MCP server"では、下記のように表現する
"command" : "npx",
"args" : ["-y", "@playwright/mcp@latest"]
• URL で接続する書き方：
https://learn.microsoft.com/api/mcp
•有効になる範囲：そのプロジェクトだけか、すべてか :
プロジェクトごとに有効

- 気づき・疑問：
【基礎】
・エージェント側を変えずに、サーバー側だけで機能を追加できることが分かった。一方で、docstring と型ヒントがツールの説明文・引数の情報としてdirectに使われるため、モデルのツール選択に影響するという点で書き方が非常に重要だと考えた。

【実装】
・範囲外の引数を return で返しても、失敗ではなくraiseの内容が [tool return] に入り、出力内容がユーザーへの説明性に長けていると感じた。想定した範囲外入力では例外より分かりやすい戻り値が適切そうだと考えた。一方で、lecture が負の値や文字列相当の場合にも安全に対応できるかが気になった。

【発展】
・演習の app/mcp_servers.json は MCP サーバーごとに command または url を指定する形式だが、VS Code のワークスペース設定は .vscode/mcp.json に servers を記述する点、npx のようなコマンドに args を配列で渡す点が違いだと感じた。VSCodeの形式であれば、例えば実際のプロジェクトにおいて、チーム共有の設定と、各個人の全プロジェクトに共通する設定とで、サーバー分けられそうだと気づいた。