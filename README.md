# 確認した環境
Ubuntu22.04

# 手順
1. ターミナルで```sudo rfcomm connect 0 XX:XX:XX:XX:XX:XX 1```を実行

   a. ```XX:XX:XX:XX:XX:XX```はmindwaveのMACアドレス
3. 接続出来たらそのまま別ターミナルで```docker compose up --build```
