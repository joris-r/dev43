# Shipping quote: scenarios

## Box to Germany

Start:
- The server is running.

Steps:
1. The website asks for a box of 2.5 kg, 40 × 30 × 20 cm, to `de`,
   standard.
2. It gets 22.00 EUR in 4 days: its volume counts as 4.8 kg, so 4
   extra kilograms at 2.50 on a base of 12.00.

## Express letter refused

Start:
- The command `ship` is installed on the counter's workstation.

Steps:
1. A counter clerk runs `ship quote letter FR --express`.
2. They are told there is no express service for this shipment.
