# Resultados de la evaluación

30 mensajes etiquetados en `evaluacion/mensajes.jsonl`. El tiempo medio se mide con el modelo ya cargado en memoria.

| Método | Número | Estado | Fecha | Todo correcto | Tiempo medio |
|---|---|---|---|---|---|
| LLM (llama3.2) | 100% | 100% | 93% | 93% | 0.60 s |
| Regex | 77% | 47% | 70% | 47% | 0.00 s |

## Fallos

### LLM (llama3.2)

- Reserva 1290 recibida, pendiente de confirmación por parte del anfitrión.
  - esperado: 1290 · pendiente · sin fecha
  - obtenido: 1290 · pendiente · 2024-01-01
- La reserva 1188 sigue en espera de pago.
  - esperado: 1188 · pendiente · sin fecha
  - obtenido: 1188 · pendiente · 2023-12-01

### Regex

- Hola! Les escribo por la reserva 4821, al final no podremos viajar, por favor anúlenla.
  - esperado: 4821 · cancelada · sin fecha
  - obtenido: 4821 · pendiente · sin fecha
- Booking confirmation #88213: check-in on 2026-12-20, 2 guests.
  - esperado: 88213 · confirmada · 2026-12-20
  - obtenido: 88213 · pendiente · 2026-12-20
- El huésped de la reserva BK-5521 quiere mover su llegada al 3 de enero de 2027.
  - esperado: BK-5521 · modificada · 2027-01-03
  - obtenido: sin resultado
- Your reservation 66120 has been cancelled by the guest.
  - esperado: 66120 · cancelada · sin fecha
  - obtenido: sin resultado
- Buenas tardes, confirmo la reserva número 3301 para el 5 de marzo de 2027. Gracias!
  - esperado: 3301 · confirmada · 2027-03-05
  - obtenido: 3301 · pendiente · sin fecha
- Reservation HM-20931 modified: new check-in date 2027-05-01
  - esperado: HM-20931 · modificada · 2027-05-01
  - obtenido: sin resultado
- Reserva 1290 recibida, pendiente de confirmación por parte del anfitrión.
  - esperado: 1290 · pendiente · sin fecha
  - obtenido: 1290 · confirmada · sin fecha
- Se canceló la reserva 7702 del 20/06/2027 por falta de pago.
  - esperado: 7702 · cancelada · 2027-06-20
  - obtenido: 7702 · pendiente · 2027-06-20
- Hi, I'd like to change my booking #45821 to arrive on 2027-07-10 instead.
  - esperado: 45821 · modificada · 2027-07-10
  - obtenido: 45821 · pendiente · 2027-07-10
- El cliente de la reserva 5167 pidió anularla, ya no viene.
  - esperado: 5167 · cancelada · sin fecha
  - obtenido: 5167 · pendiente · sin fecha
- Reserva 2045: el huésped agregó una noche más, ahora sale el 15/09/2027.
  - esperado: 2045 · modificada · 2027-09-15
  - obtenido: 2045 · pendiente · 2027-09-15
- Confirmed! Booking 99012 for October 3, 2027.
  - esperado: 99012 · confirmada · 2027-10-03
  - obtenido: sin resultado
- Tenemos una nueva reserva, la 3920, para el 24 de diciembre de 2026. Aún no paga.
  - esperado: 3920 · pendiente · 2026-12-24
  - obtenido: sin resultado
- Reservation ABX-7731 confirmed for 2027-01-30.
  - esperado: ABX-7731 · confirmada · 2027-01-30
  - obtenido: sin resultado
- Guest from booking 30417 asked to cancel. Refund processed.
  - esperado: 30417 · cancelada · sin fecha
  - obtenido: sin resultado
- Hola, quiero mover mi reserva 2290 al 17 de mayo de 2027.
  - esperado: 2290 · modificada · 2027-05-17
  - obtenido: 2290 · pendiente · sin fecha
