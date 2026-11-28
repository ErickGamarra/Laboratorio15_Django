#!/bin/bash
# Ejercicio 12: datos invalidos y datos alterados contra la API del panel de UrbanTrend
B=http://127.0.0.1:8000/api
tok(){ curl -s -X POST $B/panel/login/ -H "Content-Type: application/json" -d "{\"username\":\"$1\",\"password\":\"$2\"}" | jq -r .token; }
T_ADM=$(tok admin_ut 'UrbanAdmin#2026'); T_OP=$(tok operador_ut 'UrbanOper#2026')
envia(){ # titulo metodo ruta token json
  printf '\e[1m%s\e[0m\n  %s %s %s\n  -> ' "$1" "$2" "$3" "$5"
  curl -s -X "$2" "$B$3" -H "Authorization: Token $4" -H "Content-Type: application/json" -d "$5" -w '  [HTTP %{http_code}]\n'
}
envia "1. Producto con precio 0" POST /productos/ $T_ADM '{"nombre":"Polo Test","precio":"0","stock":5,"categoria":1}'
envia "2. Producto con stock fuera de rango" POST /productos/ $T_ADM '{"nombre":"Polo Test","precio":"59.90","stock":50000,"categoria":1}'
envia "3. Producto con nombre repetido" POST /productos/ $T_ADM '{"nombre":"polo boxy fit andes","precio":"59.90","stock":5,"categoria":1}'
envia "4. Venta sin productos" POST /ventas/ $T_OP '{"cliente":1,"items":[]}'
envia "5. Venta con cantidad 0" POST /ventas/ $T_OP '{"cliente":1,"items":[{"producto":1,"cantidad":0}]}'
envia "6. Venta de producto sin stock" POST /ventas/ $T_OP '{"cliente":1,"items":[{"producto":5,"cantidad":1}]}'
envia "7. Venta con estado inicial alterado" POST /ventas/ $T_OP '{"cliente":1,"estado":"ENTREGADO","items":[{"producto":1,"cantidad":1}]}'
envia "8. Venta con total y usuario alterados" POST /ventas/ $T_OP '{"cliente":2,"items":[{"producto":1,"cantidad":2},{"producto":3,"cantidad":1}],"total":"1.00","registrado_por":"admin_ut"}'
VID=$(curl -s $B/ventas/ -H "Authorization: Token $T_OP" | jq -r '.[0].id')
envia "9. Salto de estado no permitido" PATCH /ventas/$VID/ $T_OP '{"estado":"ENTREGADO"}'
envia "10. Cambio de cliente en venta registrada" PATCH /ventas/$VID/ $T_OP '{"cliente":1}'
printf '\e[1m11. Respuestas sin contraseñas\e[0m\n  '
for r in "POST /panel/login/" "GET /panel/perfil/" "GET /ventas/" "GET /productos/"; do
  set -- $r
  if [ "$1" = POST ]; then out=$(curl -s -X POST $B$2 -H "Content-Type: application/json" -d '{"username":"operador_ut","password":"UrbanOper#2026"}')
  else out=$(curl -s $B$2 -H "Authorization: Token $T_OP"); fi
  echo "$out" | grep -qiE 'password|pbkdf2' && printf '%s: EXPONE  ' "$2" || printf '%s: sin password  ' "$2"
done; echo
