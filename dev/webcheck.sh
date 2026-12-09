#!/bin/sh
# exercise the browser interface over real HTTP
PORT=8100
( sleep 5
  printf 'page: '; curl -s -m 4 -o /tmp/p.html -w '%{http_code} ' "http://127.0.0.1:$PORT/"; wc -c < /tmp/p.html
  printf 'css:  '; curl -s -m 4 -o /dev/null -w '%{http_code}\n' "http://127.0.0.1:$PORT/webui.css"
  printf 'js:   '; curl -s -m 4 -o /dev/null -w '%{http_code}\n' "http://127.0.0.1:$PORT/webui.js"
  printf 'state:'; curl -s -m 4 "http://127.0.0.1:$PORT/api/state" | head -c 200; echo
  printf 'look: '; curl -s -m 8 "http://127.0.0.1:$PORT/api/cmd?c=look" | head -c 120; echo
  printf 'drive:'; curl -s -m 12 "http://127.0.0.1:$PORT/api/cmd?c=drive%28l3%29" | head -c 200; echo
  printf 'new:  '; curl -s -m 8 "http://127.0.0.1:$PORT/api/new" | head -c 90; echo
) &
timeout 22 ../swipl/bin/swipl.exe -q -f lastloop.pl -g "reset_state(normal),start_web_ui($PORT),sleep(14)" -t halt 2>&1 | tr -d '\r' | tail -2
