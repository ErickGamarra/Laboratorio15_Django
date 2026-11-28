#!/bin/bash
# Ejercicio 11: permisos del panel de UrbanTrend con tres perfiles (sin sesion, operador y administrador)
B=http://127.0.0.1:8000/api
tok(){ curl -s -X POST $B/panel/login/ -H "Content-Type: application/json" -d "{\"username\":\"$1\",\"password\":\"$2\"}" | jq -r .token; }
T_OP=$(tok operador_ut 'UrbanOper#2026')
T_OP2=$(tok operador2_ut 'UrbanOper2#2026')
T_ADM=$(tok admin_ut 'UrbanAdmin#2026')
req(){ # metodo ruta token [json] -> imprime codigo
  local h=(); [ -n "$3" ] && h=(-H "Authorization: Token $3")
  curl -s -o /tmp/ej11_resp.json -w '%{http_code}' -X "$1" "$B$2" "${h[@]}" -H "Content-Type: application/json" ${4:+-d "$4"}
}
fila(){ printf '%-34s %-11s %-11s %-11s\n' "$@"; }
PROD='{"nombre":"Gorra Snapback Tag","precio":"49.90","stock":15,"categoria":1}'
fila "ACCION" "SIN SESION" "OPERADOR" "ADMIN"
echo "---------------------------------- productos ---------------------------------"
fila "Listar   GET /productos/" $(req GET /productos/) $(req GET /productos/ $T_OP) $(req GET /productos/ $T_ADM)
c1=$(req POST /productos/ "" "$PROD"); c2=$(req POST /productos/ $T_OP "$PROD"); c3=$(req POST /productos/ $T_ADM "$PROD"); PID=$(jq -r .id /tmp/ej11_resp.json)
fila "Crear    POST /productos/" $c1 $c2 "$c3"
fila "Editar   PATCH /productos/$PID/" $(req PATCH /productos/$PID/ "" '{"stock":20}') $(req PATCH /productos/$PID/ $T_OP '{"stock":20}') $(req PATCH /productos/$PID/ $T_ADM '{"stock":20}')
fila "Eliminar DELETE /productos/$PID/" $(req DELETE /productos/$PID/) $(req DELETE /productos/$PID/ $T_OP) $(req DELETE /productos/$PID/ $T_ADM)
echo "---------------------------------- ventas (pedidos del panel) ----------------"
VENTA='{"cliente":1,"items":[{"producto":2,"cantidad":1}]}'
fila "Listar   GET /ventas/" $(req GET /ventas/) $(req GET /ventas/ $T_OP) $(req GET /ventas/ $T_ADM)
c1=$(req POST /ventas/ "" "$VENTA"); c3=$(req POST /ventas/ $T_ADM "$VENTA"); c2=$(req POST /ventas/ $T_OP "$VENTA"); VID=$(jq -r .id /tmp/ej11_resp.json)
fila "Crear    POST /ventas/" $c1 $c2 $c3
fila "Editar   PATCH /ventas/$VID/" $(req PATCH /ventas/$VID/ "" '{"estado":"PAGADO"}') $(req PATCH /ventas/$VID/ $T_OP '{"estado":"PAGADO"}') $(req PATCH /ventas/$VID/ $T_ADM '{"estado":"ENVIADO"}')
fila "Eliminar DELETE /ventas/$VID/" $(req DELETE /ventas/$VID/) $(req DELETE /ventas/$VID/ $T_OP) $(req DELETE /ventas/$VID/ $T_ADM)
echo "---------------------------------- registros privados ------------------------"
c2=$(req POST /ventas/ $T_OP "$VENTA"); VID=$(jq -r .id /tmp/ej11_resp.json)
fila "operador2 GET /ventas/$VID/ (ajena)" "-" "$(req GET /ventas/$VID/ $T_OP2)" "-"
fila "operador2 PATCH /ventas/$VID/ (ajena)" "-" "$(req PATCH /ventas/$VID/ $T_OP2 '{"estado":"CANCELADO"}')" "-"
echo
echo "Ventas que ve operador_ut:  $(curl -s $B/ventas/ -H "Authorization: Token $T_OP" | jq -c '[.[] | "\(.id):\(.registrado_por)"]')"
echo "Ventas que ve operador2_ut: $(curl -s $B/ventas/ -H "Authorization: Token $T_OP2" | jq -c '[.[] | "\(.id):\(.registrado_por)"]')"
echo "Ventas que ve admin_ut:     $(curl -s $B/ventas/ -H "Authorization: Token $T_ADM" | jq -c '[.[] | "\(.id):\(.registrado_por)"]')"
