# ML-Full-Profit-Sentinel (MERCADOLIVRE)

Automates real-time net margin calculation by cross-referencing Mercado Livre payout reports with SKU-level landed costs, automatically flagging listings where Mercado Envios Full storage fees and commission tiers erode profitability below a defined floor.

- **Live Cloud Console & OAuth Install:** https://www.cronorio.com.br/platform-hub/apps/mercadolivre/ml-full-profit-sentinel
- **REST Execution Endpoint:** `https://www.cronorio.com.br/platform-hub/api/mercadolivre/ml-full-profit-sentinel/execute`
- **Webhook Receiver:** `https://www.cronorio.com.br/platform-hub/webhooks/mercadolivre/ml-full-profit-sentinel`
- **Commercial License (Stripe / PIX):** https://www.cronorio.com.br/venture-studio/apps/ml-full-profit-sentinel/checkout.php?plan=Pro&amount=79

## Run Tests Locally
```bash
pytest test_handler.py -v
```
