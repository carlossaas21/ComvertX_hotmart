# ComvertX · Hotmart

Receptor piloto independente do webhook Hotmart 2.0.0. Autentica pelo cabeçalho X-HOTMART-HOTTOK e confirma o recebimento após persistir o ID do evento, o tipo, a referência da transação quando disponível e o horário de ingestão. Os reenvios com o mesmo ID são deduplicados. O corpo e os dados de contato não são gravados.

| Fluxo | Evento ou campo | Como será usado |
| --- | --- | --- |
| Compra aprovada | PURCHASE_APPROVED, data.purchase.transaction | Correlacionar pagamento com lembretes da mesma transação |
| Abandono | PURCHASE_OUT_OF_SHOPPING_CART | Validar a chave de correlação em teste do painel |
| Boleto gerado | PURCHASE_BILLET_PRINTED | Confirmar disponibilidade para o produto e dados do boleto no teste |
| Pix pendente | data.purchase.payment.type = PIX | Confirmar no painel o evento antes do pagamento e a disponibilidade do código e vencimento |

Configure HOTMART_HOTTOK com o segredo da conta piloto e HOTMART_DB_PATH=/data/hotmart.sqlite em um volume persistente. No painel da Hotmart, use a versão 2.0.0 e faça um teste em POST /webhooks/hotmart. GET /health indica que o processo está no ar. A integração OAuth com a API de vendas é separada da autenticação deste receptor.

Esta fase cobre uma conta piloto e ingestão de metadados. Automações, cancelamento de lembretes e vínculo com contas da ComvertX ainda não estão habilitados.

## Referências

- [Eventos de pedido e campos de pagamento](https://developers.hotmart.com/docs/pt-BR/2.0.0/webhook/purchase-webhook/)
- [Abandono de carrinho e Hottok](https://developers.hotmart.com/docs/pt-BR/2.0.0/webhook/cart-abandonment-webhook/)
- [Autenticação da API](https://developers.hotmart.com/docs/pt-BR/start/app-auth/)
