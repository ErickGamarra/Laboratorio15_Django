#!/bin/bash
# Ejercicio 5: matriz de permisos de Café Andino con tres perfiles (sin sesion, cliente y administrador)
B=http://127.0.0.1:8000/api
tok(){ curl -s -X POST $B/login/ -H "Content-Type: application/json" -d "{\"username\":\"$1\",\"password\":\"$2\"}" | jq -r .token; }
T_ANA=$(tok ana 'Ana#Andino26')
T_ADM=$(tok admin_cafe 'Admin#Andino26')
codigo(){ # metodo ruta token [json]
  local h=(); [ -n "$3" ] && h=(-H "Authorization: Token $3")
  curl -s -o /dev/null -w '%{http_code}' -X "$1" "$B$2" "${h[@]}" -H "Content-Type: application/json" ${4:+-d "$4"}
}
NUEVO='{"nombre":"Prueba","precio":"5.00","stock":3,"activo":true}'
printf '%-40s %-12s %-12s %-12s\n' "ACCION" "SIN SESION" "CLIENTE" "ADMIN"
printf '%-40s %-12s %-12s %-12s\n' "GET    /cafe/productos/ (listar)" $(codigo GET /cafe/productos/) $(codigo GET /cafe/productos/ $T_ANA) $(codigo GET /cafe/productos/ $T_ADM)
printf '%-40s %-12s %-12s %-12s\n' "GET    /cafe/productos/1/ (detalle)" $(codigo GET /cafe/productos/1/) $(codigo GET /cafe/productos/1/ $T_ANA) $(codigo GET /cafe/productos/1/ $T_ADM)
ID=$(curl -s -X POST $B/cafe/productos/ -H "Authorization: Token $T_ADM" -H "Content-Type: application/json" -d "$NUEVO" | jq -r .id)
printf '%-40s %-12s %-12s %-12s\n' "POST   /cafe/productos/ (crear)" $(codigo POST /cafe/productos/ "" "$NUEVO") $(codigo POST /cafe/productos/ $T_ANA "$NUEVO") "201 (id $ID)"
printf '%-40s %-12s %-12s %-12s\n' "PATCH  /cafe/productos/$ID/ (editar)" $(codigo PATCH /cafe/productos/$ID/ "" '{"stock":5}') $(codigo PATCH /cafe/productos/$ID/ $T_ANA '{"stock":5}') $(codigo PATCH /cafe/productos/$ID/ $T_ADM '{"stock":5}')
printf '%-40s %-12s %-12s %-12s\n' "DELETE /cafe/productos/$ID/ (eliminar)" $(codigo DELETE /cafe/productos/$ID/) $(codigo DELETE /cafe/productos/$ID/ $T_ANA) $(codigo DELETE /cafe/productos/$ID/ $T_ADM)
printf '%-40s %-12s %-12s %-12s\n' "GET    /cafe/pedidos/ (listar)" $(codigo GET /cafe/pedidos/) $(codigo GET /cafe/pedidos/ $T_ANA) $(codigo GET /cafe/pedidos/ $T_ADM)
printf '%-40s %-12s %-12s %-12s\n' "GET    /cafe/pedidos/1/ (propio de Ana)" $(codigo GET /cafe/pedidos/1/) $(codigo GET /cafe/pedidos/1/ $T_ANA) $(codigo GET /cafe/pedidos/1/ $T_ADM)
printf '%-40s %-12s %-12s %-12s\n' "GET    /cafe/pedidos/3/ (de Luis)" $(codigo GET /cafe/pedidos/3/) $(codigo GET /cafe/pedidos/3/ $T_ANA) $(codigo GET /cafe/pedidos/3/ $T_ADM)
echo
echo "Pedidos que ve Ana:   $(curl -s $B/cafe/pedidos/ -H "Authorization: Token $T_ANA" | jq -c '[.[].id]')"
echo "Pedidos que ve admin: $(curl -s $B/cafe/pedidos/ -H "Authorization: Token $T_ADM" | jq -c '[.[].id]')"
